<script>
  import { onMount } from "svelte";
  import { goto } from "$app/navigation";
  import Loader from "$lib/components/bits-ui/baseComponents/Loader.svelte";
  import { check } from "@tauri-apps/plugin-updater";
  import LogoLoader from "$lib/components/LogoLoader.svelte";
  import { isInternalBackendUp } from "$lib/components/recurentActions.svelte";

  let step = $state("Démarrage");
  let stepIsError = $state(false);

  async function isUpdate() {
    step = "Recherche des mises à jour";
    try {
      let update = await check();
      if (update) return true;
      else return false;
    } catch (error) {
      return false;
    }
    step = "Recherche terminée, suite du chargement";
  }

  async function waitForBackend() {
    // Function returns true if backend couldn't start
    step = "Attente du démarrage des services";
    let count = 0;
    // Time after which backend is considered to have crashed (in secs)
    const timeout = 10;
    const interval = setInterval(async () => {
      count += 1;
      const up = await isInternalBackendUp();
      console.warn(count);
      if (up) {
        clearInterval(interval);
        step = "Service démarré";
        return false;
      } else if (count > timeout * 2) {
        step =
          "ERREUR : Les services ne répondent pas. Essayez de redémarrer le logiciel";
        stepIsError = true;
        return true;
      }
    }, 500);
  }

  onMount(async () => {
    const isUpdateAvailable = await isUpdate();

    // Waiting for backend to start if it did not already:
    if (await waitForBackend()) return;
    console.info("Backend detected as up and running.");

    // Check for updates
    if (isUpdateAvailable) {
      console.log("Update detected, redirecting to update...");
      goto("/update");
    } else {
      console.log("No update detected, redirecting to auth...");
      goto("/authentication");
    }
  });
</script>

<div class="container">
  <LogoLoader logoHeight="150px" {step} {stepIsError} />
</div>

<style>
  .container {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 100%;
  }
</style>
