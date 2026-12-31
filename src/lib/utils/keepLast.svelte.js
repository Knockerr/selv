// Used in each CreationProgress component
import { uiStore } from "$lib/components/bits-ui/uiComponentsStore.svelte";
import { onMount } from "svelte";

let serverCreationTrigger = $derived(
  uiStore.properties.get("serverCreationTrigger"),
);

const last = new Map();

export function initKeepLast() {
  $effect(() => {
    serverCreationTrigger;
    last.clear();
  });
}
export function keepLast(step, infos) {
  if (infos.step === step) {
    last.set(step, {
      ...infos,
    });
  }

  return last.get(step) ?? { progress: 0, progressRaw: 0, total: 0 };
}
