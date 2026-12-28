<script>
  import { onDestroy, onMount } from "svelte";
  import Dialog from "./bits-ui/baseComponents/dialog.svelte";
  import ProgressBar from "./bits-ui/baseComponents/ProgressBar.svelte";
  import { uiStore } from "./bits-ui/uiComponentsStore.svelte";
  import SpacedLabel from "./bits-ui/baseComponents/SpacedLabel.svelte";
  import StepBlock from "./bits-ui/StepBlock.svelte";

  let open = $state(false);

  let javaDlInfos = $state({});

  let jarDlInfos = $state({});

  let jarExtraction = $state(false);

  function handleJavaDownload(data) {
    if (data.status == "downloading") {
      if (data.total && data.progress) {
        javaDlInfos.status = "current";
        javaDlInfos.total = data.total;
        javaDlInfos.progress = data.progress;
      }
      javaDlInfos.progressRaw = data.downloaded;
    } else if (data.status == "downloaded") {
      javaDlInfos.status = "finished";
      javaDlInfos.progress = 100;
      javaDlInfos.progressRaw = javaDlInfos.total;
    } else if (data.status == "existing") {
      javaDlInfos.status = "skipped";
    } else if (data.status == "error") {
      javaDlInfos.status = "error";
    }
  }

  function handleJarDownload(data) {
    if (data.status == "downloading") {
      if (data.total && data.progress) {
        jarDlInfos.status = "current";
        jarDlInfos.total = data.total;
        jarDlInfos.progress = data.progress;
      }
      jarDlInfos.progressRaw = data.downloaded;
    } else if (data.status == "downloaded") {
      jarDlInfos.status = "finished";
      jarDlInfos.progress = 100;
      jarDlInfos.progressRaw = jarDlInfos.total;
    } else if (data.status == "existing") {
      jarDlInfos.status = "skipped";
    } else if (data.status == "error") {
      jarDlInfos.status = "error";
    }
  }

  let progressWs;
  function trackServerCreationProgress() {
    progressWs = new WebSocket(`ws://127.0.0.1:40401/ws/creationProgress`);

    progressWs.onopen = () => {
      console.info("Succesfully connected to creationProgress ws");

      javaDlInfos = {
        status: "",
        progress: 0,
        progressRaw: 0,
        total: 0,
      };

      jarDlInfos = {
        status: "",
        progress: 0,
        progressRaw: 0,
        total: 0,
      };
    };

    progressWs.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.warn("DATA");
      console.warn(data);
      if (!data) return;
      const creationStep = data.step;

      switch (creationStep) {
        case "javaDownload":
          handleJavaDownload(data);
          break;
        case "jarDownload":
          handleJarDownload(data);
          break;
        default:
          console.warn("Couldn't match " + creationStep + " creationStep");
      }
    };

    progressWs.onerror = (err) => {
      console.error("Error in creationProgress ws : " + "err");
    };

    progressWs.onclose = () => {
      console.debug("Closed creationProgress ws");
    };
  }

  onDestroy(() => {
    if (progressWs && progressWs.OPEN) progressWs.close();
  });

  $effect(() => {
    if (open) trackServerCreationProgress();
    else if (progressWs && progressWs.OPEN) progressWs.close();
  });
</script>

<Dialog name="serverCreationProgress" title="Création du serveur" bind:open>
  <div class="wrapper">
    <StepBlock status={javaDlInfos.status}>
      <SpacedLabel
        left="Téléchargement de Java"
        right={`${javaDlInfos.progressRaw}/${javaDlInfos.total}`}
        rightMuted
      />
      <ProgressBar width="200px" progress={javaDlInfos.progress} />
    </StepBlock>
    <StepBlock status={jarDlInfos.status}>
      <SpacedLabel
        left="Téléchargement des fichiers serveur"
        right={`${jarDlInfos.progressRaw}/${jarDlInfos.total}`}
        rightMuted
      />
      <ProgressBar width="200px" progress={jarDlInfos.progress} />
    </StepBlock>
  </div>
</Dialog>

<style>
  .wrapper {
    display: flex;
    flex-direction: column;
    gap: 50px;
    height: 100%;
    width: 100%;
  }
</style>
