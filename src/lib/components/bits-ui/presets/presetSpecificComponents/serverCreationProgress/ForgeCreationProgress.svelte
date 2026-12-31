<script>
  import ProgressBar from "$lib/components/bits-ui/baseComponents/ProgressBar.svelte";
  import SpacedLabel from "$lib/components/bits-ui/baseComponents/SpacedLabel.svelte";
  import StepIndicator from "$lib/components/bits-ui/baseComponents/StepIndicator.svelte";
  import StepBlock from "$lib/components/bits-ui/StepBlock.svelte";
  import { keepLast } from "$lib/utils/keepLast.svelte";

  const { currentStepInfos } = $props();

  const urlsFetchInfos = $derived(keepLast("urlsFetching", currentStepInfos));
  const javaDlInfos = $derived(keepLast("javaDownload", currentStepInfos));
  const jarDlInfos = $derived(keepLast("jarDownload", currentStepInfos));
  const forgeInstallationInfos = $derived(keepLast("forgeInstall", currentStepInfos));
</script>

<StepBlock status={javaDlInfos.status}>
  <SpacedLabel
    left="Téléchargement de Java"
    right={`${javaDlInfos.progressRaw || 0}/${javaDlInfos.total || 0}`}
    rightMuted
  />
  <ProgressBar
    width="200px"
    progress={javaDlInfos.status == "skipped" ? 100 : javaDlInfos.progress}
  />
</StepBlock>
<StepBlock status={urlsFetchInfos.status}>
  <SpacedLabel left="Récuperation des liens de téléchargement" rightMuted />
</StepBlock>
<StepBlock status={jarDlInfos.status}>
  <SpacedLabel
    left="Téléchargement des fichiers serveur"
    right={`${jarDlInfos.progressRaw}/${jarDlInfos.total}`}
    rightMuted
  />
  <ProgressBar
    width="200px"
    progress={jarDlInfos.status == "skipped" ? 100  : jarDlInfos.progress}
  />
</StepBlock>
<StepBlock status={forgeInstallationInfos.status}>
  <SpacedLabel
    left="Création du serveur forge"
    right="Cette opération peut prendre quelque minutes"
    rightMuted
  />
</StepBlock>
