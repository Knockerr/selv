<script>
  import { onMount } from "svelte";
  import Logo from "./Logo.svelte";

  const { logoWidth, logoHeight, step, stepIsError = false } = $props();

  let dots = $state(0);
  const stepDisplay = $derived(stepIsError ? step : step + ".".repeat(dots));

  $effect(() => {
    const interval = setInterval(() => (dots = (dots + 1) % 4), 300);
    return () => clearInterval(interval);
  });
</script>

<div class="logoLoader">
  <Logo width={logoWidth} height={logoHeight} full />
  <span class="step" style:color={stepIsError ? "var(--dangerous)" : undefined}>
    {stepDisplay}
  </span>
</div>

<style>
  .logoLoader {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 15px;
    user-select: none;
  }

  span {
    font-size: 0.85rem;
    color: var(--foreground-alt);
  }
</style>
