<script>
  import { goto } from "$app/navigation";
  import BackButton from "$lib/components/BackButton.svelte";
  import Button from "$lib/components/bits-ui/baseComponents/Button.svelte";
  import ClickableText from "$lib/components/bits-ui/baseComponents/ClickableText.svelte";
  import Confirm from "$lib/components/bits-ui/baseComponents/Confirm.svelte";
  import { uiStore } from "$lib/components/bits-ui/uiComponentsStore.svelte";
  import Icon from "$lib/components/Icon.svelte";
  import Console from "$lib/components/panel/console.svelte";
  import DataDisplayer from "$lib/components/panel/dataDisplayer.svelte";
  import PanelTabList from "$lib/components/panel/panelTabList.svelte";
  import {
    getServer,
    postServer,
    postServerWithCredentials,
    startServer as startServerFn,
    stopServer as stopServerFn,
  } from "$lib/components/recurentActions.svelte";
  import { pathDb } from "$lib/icons/pathDb";
  import { sidebarStore } from "$lib/sideBarsStore.svelte";
  import { folderSystem } from "$lib/stores/folderSystem.svelte";
  import { stats } from "$lib/stores/stats.svelte";
  import { onDestroy, onMount, untrack } from "svelte";

  function formatSecs(totalSecs) {
    let mins = Math.floor(totalSecs / 60);
    let secs = totalSecs % 60;

    return Array(mins, secs);
  }

  // TODO : Group all the fetches in one request

  let serverName = $state("Récuperation...");
  let serverIp = $state("");
  let ramUsage = $state(0);
  let maxRam = $state(0);
  let cpuUsage = $state(0);
  let uptime = $state(0);
  let uptimeFormatted = $derived(formatSecs(uptime));
  let onlinePlayers = $state(0);
  let serverStatus = $state("");
  let emptyMessage = $state("");

  let recovery = false;

  let consoleContent = $state("");

  const params = new URLSearchParams(window.location.search);
  let uuid = params.get("uuid") ?? "demoUuid";

  async function checkForEula() {
    // Return true if need to accept EULA
    const data = await getServer(uuid, "creationStep");
    if (data.creationStep == "waitingEula") {
      uiStore.openDialog("eulaConfirm");
      return true;
    }
  }

  async function checkForServerfileState() {
    // Return true if need to accept EULA
    const data = await getServer(uuid, "creationStep");
    if (data.creationStep == "serverFile") {
      // TODO : switch server current state to a ws conn
      emptyMessage = "Création des fichiers...";
      return true;
    }
  }

  async function startTunnel() {
    const res = await getServer(uuid, "tunnel/domain");
    const serverDomain = res.domain;
    if (serverDomain) await postServerWithCredentials(uuid, "tunnel/start");
  }

  async function stopTunnel() {
    const res = await getServer(uuid, "tunnel/domain");
    const serverDomain = res.domain;
    if (!serverDomain) return;
    // Prevent error if the fetch fails (if user registers server while server is running)
    try {
      await postServerWithCredentials(uuid, "tunnel/stop", true);
    } catch {
      console.warn(
        "Impossible to stop tunnel for " +
          uuid +
          ". This could be caused by a user registering the server on remote while it was running and isn't a problem in that case.",
      );
    }
  }

  async function startServer() {
    const needEula = await checkForEula();
    if (needEula) return;
    consoleContent = "";
    postServer(uuid, "start");
    serverStatus = "on";
    checkForServerfileState();
    hookConsole();
    hookMetrics();
    startTunnel();
  }

  async function stopServer() {
    serverStatus = "closing";

    await postServer(uuid, "stop");
    consoleWs?.close();
    metricsWs?.close();

    stopTunnel();

    serverStatus = "off";
  }

  async function getStatus() {
    const data = await getServer(uuid, "status");
    console.log("Server status detected as", data.status);
    return data.status;
  }

  async function upddateStatus() {
    serverStatus = await getStatus();
  }

  async function getUptime() {
    const uptimeReq = fetch(
      "http://localhost:40401/api/servers/" + uuid + "/sessionUptime",
      {
        method: "GET",
      },
    )
      .then((res) => res.json())
      .then((data) => {
        uptime = data.sessionUptime;
      })
      .catch((err) => console.error(err));
  }

  async function getRam() {
    const data = await getServer(uuid, "datas");
    const serverDatas = data.datas;
    maxRam = serverDatas.max_ram;
  }

  $effect(() => {
    if (serverStatus == "on") {
      emptyMessage = "Démarrage en cours...";
    } else if (serverStatus == "off") {
      emptyMessage = "Serveur éteint";
    }
  });

  function getServerIp() {
    serverIp = fetch("http://localhost:40401/api/servers/" + uuid + "/ip", {
      method: "GET",
    })
      .then((res) => res.json())
      .then((data) => {
        console.log("data", data.ip);
        serverIp = data.ip;
      })
      .catch((err) => console.error(err));
  }

  function capitalize(str) {
    return String(str).charAt(0).toUpperCase() + String(str).slice(1);
  }

  function getServerName() {
    fetch("http://localhost:40401/api/servers/" + uuid + "/name", {
      method: "GET",
    })
      .then((res) => res.json())
      .then((data) => {
        serverName = capitalize(data.name);
      })
      .catch((err) => console.error(err));
  }

  let consoleWs = $state();
  function hookConsole() {
    consoleWs = new WebSocket(
      `ws://localhost:40401/ws/servers/${uuid}/hooks/console`,
    );

    consoleWs.onopen = () => {
      console.info("Connected to console hook");
    };

    consoleWs.onmessage = (event) => {
      consoleContent += event.data + "\n";
      if (event.data.includes("agree to the EULA in order to run the server")) {
        checkForEula();
      }
    };

    consoleWs.onerror = (err) => {
      console.error("Error : ", err);
    };

    consoleWs.onclose = () => {
      console.info("Closed console webSocket.");
    };
  }

  let metricsWs;
  function hookMetrics() {
    metricsWs = new WebSocket(
      `ws://localhost:40401/ws/servers/${uuid}/hooks/metrics`,
    );

    metricsWs.onopen = () => {
      console.info("Connected to metrics hook");
    };

    metricsWs.onmessage = (event) => {
      const datas = JSON.parse(event.data);
      console.warn(datas);
      ramUsage = datas.ram;
      cpuUsage = datas.cpu;
      onlinePlayers = datas.players;
    };

    metricsWs.onerror = (err) => {
      console.error("Error : ", err);
    };

    metricsWs.onclose = () => {
      console.info("Closed metrics webSocket.");
    };
  }

  async function recoverConsoleLogs() {
    consoleContent = "";
    let serverLogs = [];
    await fetch("http://localhost:40401/api/servers/" + uuid + "/logs", {
      method: "GET",
    })
      .then((res) => res.json())
      .then((data) => {
        serverLogs = data.logs;
        serverLogs.forEach((line) => {
          consoleContent += line;
        });
      })
      .catch((err) => console.error(err));
  }

  let uptimeInterval;

  onMount(async () => {
    sidebarStore.setCurrentTab("panel", "Console");
    stats.setLastVisitedServer(uuid);
    stats.addRecentServer(uuid);

    getServerName();
    getRam();

    getServerIp();
    uptimeInterval = setInterval(() => {
      if (!(serverStatus == "on")) {
        uptime = 0;
        return;
      }
      uptime += 1;
    }, 1000);

    serverStatus = await getStatus();

    if (serverStatus === "on") {
      recoverConsoleLogs();
      getUptime();
      hookConsole();
      hookMetrics();
    }
  });

  onDestroy(() => {
    if (serverStatus === "on") {
      consoleWs.close();
      metricsWs.close();
    }
    clearInterval(uptimeInterval);
  });
</script>

<div class="container">
  <div class="backTextContainer">
    <BackButton
      onclick={() => {
        goto("/core/serverList");
      }}
    >
      Retour
    </BackButton>
  </div>
  <h1 class="title">{serverName}</h1>

  <div class="rightSideElemsContainer">
    <Console
      {consoleWs}
      {consoleContent}
      {uuid}
      bind:content={consoleContent}
      {emptyMessage}
    />
    <div class="executionPanel">
      <div class="buttonsRow">
        <Button
          onclick={() => {
            startServer();
          }}
          style="width: 85px; height:45px; background-color:rgba(80, 80, 255, 0.9); letter-spacing:1px;"
          disabled={!(serverStatus === "off")}
          iconPath=""
        >
          START
        </Button>
        <Button
          onclick={() => {
            stopServer();
          }}
          style="width: 85px; height:45px; background-color:rgba(255, 25, 25, 0.8); letter-spacing:1px;"
          disabled={!(serverStatus === "on")}
          iconPath=""
        >
          STOP
        </Button>
      </div>

      <ul class="datasList">
        <DataDisplayer stat="IP du serveur" bind:value={serverIp} />
        <DataDisplayer
          stat="Temps d'activité"
          unit={Array("min", "sec")}
          bind:value={uptimeFormatted}
        />
        <DataDisplayer stat="Joueurs connectés" bind:value={onlinePlayers} />
        <DataDisplayer stat="Charge CPU" unit="%" bind:value={cpuUsage} />
        <DataDisplayer
          stat="Ram utilisée"
          unit={`/ ${maxRam}o`}
          bind:value={ramUsage}
        />
      </ul>
    </div>
  </div>
</div>

<Confirm
  title="EULA"
  description="En cliquant sur 'accepter', vous confirmez accepter l'EULA de Minecraft (https://aka.ms/MinecraftEULA)."
  onConfirm={async () => {
    await postServer(uuid, "acceptEula");
    await stopServer();
    startServer();
  }}
  name="eulaConfirm"
/>

<style>
  @import url("https://fonts.googleapis.com/css2?family=Funnel+Sans:ital,wght@0,300..800;1,300..800&family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&family=Roboto:ital,wght@0,100..900;1,100..900&family=Zain:ital,wght@0,200;0,300;0,400;0,700;0,800;0,900;1,300;1,400&family=Zalando+Sans:ital,wght@0,200..900;1,200..900&display=swap");

  :root {
    --interFont: "Inter", sans-serif;
    --zalondoFont: "Zalando Sans", sans-serif;
    --zainFont: "Zain", sans-serif;
    --funnelFont: "Funnel Sans", sans-serif;
    --robotoFont: "Roboto", sans-serif;
  }

  .container {
    background-color: #030712;
    height: 100vh;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 100%;
  }

  .backTextContainer {
    position: relative;
    top: 30px;
    width: 95%;
  }

  .backTextContainer :global(button) {
    color: var(--foreground-alt);
    font-size: 1.1rem;
    align-self: flex-start;
  }

  .title {
    width: 100%;
    padding: 5px 50px;
    box-sizing: border-box;
    font-family: var(--robotFont);
    font-size: 3rem;
    font-weight: 500;
  }

  .rightSideElemsContainer {
    width: 80%;
    height: 100%;
    display: flex;
    flex-direction: row;
    align-self: flex-end;
    gap: 20px;
    margin: 0;
    position: relative;
    left: -5%;
    margin-bottom: 5%;
  }

  .executionPanel {
    display: flex;
    align-items: center;
    flex-direction: column;
    flex: 1;
    width: fit-content;
    min-width: 150px;
    max-width: 250px;
    height: 80%;
    padding-top: 10px;
  }

  .buttonsRow {
    display: flex;
    flex-direction: row;
    justify-content: space-around;
    align-items: center;
    width: 100%;
  }

  .datasList {
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 0;
    gap: 20px;
  }

  @media (max-width: 1225px) {
    .rightSideElemsContainer {
      flex-direction: column;
    }

    .executionPanel {
      flex-direction: column;
      max-height: fit-content;
    }

    .buttonsRow{
      gap: 15px;
    }

    .datasList{
      display: none;
      flex-direction: row;
    }
  }

  @media (max-height: 700px) {
    .title {
      font-size: 0;
      margin-bottom: 30px;
    }
  }
</style>
