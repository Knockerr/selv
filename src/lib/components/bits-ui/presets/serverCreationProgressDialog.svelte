<script>
  import { onDestroy, onMount, untrack } from "svelte";
  import Dialog from "../baseComponents/dialog.svelte";
  import ProgressBar from "../baseComponents/ProgressBar.svelte";
  import { uiStore } from "../uiComponentsStore.svelte";
  import SpacedLabel from "../baseComponents/SpacedLabel.svelte";
  import StepBlock from "../StepBlock.svelte";
  import ForgeCreationProgress from "./presetSpecificComponents/serverCreationProgress/ForgeCreationProgress.svelte";
  import SpigotCreationProgress from "./presetSpecificComponents/serverCreationProgress/SpigotCreationProgress.svelte";
  import PaperCreationProgress from "./presetSpecificComponents/serverCreationProgress/PaperCreationProgress.svelte";
  import VanillaCreationProgress from "./presetSpecificComponents/serverCreationProgress/VanillaCreationProgress.svelte";
  import { initKeepLast } from "$lib/utils/keepLast.svelte";
  initKeepLast();

  let open = $state(false);

  let createdServerType = $derived(uiStore.properties.get("createdServerType"));
  let serverCreationTrigger = $derived(
    uiStore.properties.get("serverCreationTrigger"),
  );

  $effect(() => {
    serverCreationTrigger;
    untrack(() => {
      // Reseting default values at each download
      currentStepInfos = {
        step: "",
        status: "",
        progress: "",
        progressRaw: "",
      };
    });
  });

  let currentStepInfos = $state({});

  function handleCreationStep(data) {
    if (!data.status) return;
    // This function tries to define all possible caracteristics.
    // Each of them will only be used if expected by the step anyways, so some of them
    //  being undefined doesn't break anything
    console.warn("DATAAS");
    console.warn(data);

    if (data.status == "running") {
      currentStepInfos.status = "current";
      currentStepInfos.total = data.total;
      currentStepInfos.progress = data.progress;
      currentStepInfos.progressRaw = data.progressRaw
        ? data.progressRaw
        : data.progress;
    } else if (data.status == "finished") {
      currentStepInfos.status = "finished";
      currentStepInfos.progress = 100;
      currentStepInfos.progressRaw = currentStepInfos.total;
    } else if (data.status == "skipped") {
      currentStepInfos.status = "skipped";
    } else if (data.status == "error") {
      currentStepInfos.status = "error";
    }
  }

  function handleForgeInstallation(data) {
    if (data.status == "installing") {
      forgeInstallationInfos.status = "current";
    } else if (data.status == "installed") {
      forgeInstallationInfos.status = "finished";
    } else {
      forgeInstallationInfos.status = "error";
    }
  }

  let progressWs;
  function trackServerCreationProgress() {
    progressWs = new WebSocket(`ws://127.0.0.1:40401/ws/creationProgress`);

    progressWs.onopen = () => {
      console.info("Succesfully connected to creationProgress ws");
    };

    progressWs.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (!data) return;
      const creationStep = data.step;

      currentStepInfos.step = creationStep;
      handleCreationStep(data);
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

<Dialog name="serverCreationProgress" title="Création du serveur" bind:open noClosing hideCloseCross>
  <div class="wrapper">
    {#if createdServerType == "vanilla"}
      <VanillaCreationProgress {currentStepInfos} />
    {:else if createdServerType == "spigot"}
      <SpigotCreationProgress {currentStepInfos} />
    {:else if createdServerType == "paper"}
      <PaperCreationProgress {currentStepInfos} />
    {:else if createdServerType == "forge"}
      <ForgeCreationProgress {currentStepInfos} />
    {/if}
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
