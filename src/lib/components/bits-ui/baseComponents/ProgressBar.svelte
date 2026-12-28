<script>
  let { progress = 0, max = 100, width = "150px", height = "12px", label, showValue = true } = $props();

  const percentage = $derived(
    max > 0 ? Math.min(100, Math.max(0, (progress / max) * 100)) : 0
  );
  const full = $derived(percentage >= 100);
</script>

<div class="wrapper">
  {#if label}
    <span class="label">{label}</span>
  {/if}

  <div class="row">
    <div
      class="component"
      class:full
      style:width
      style:height
      role="progressbar"
      aria-valuenow={Math.round(percentage)}
      aria-valuemin="0"
      aria-valuemax="100"
      aria-label={label}
    >
      <div class="filled" style:width="{percentage}%"></div>
    </div>

    {#if showValue}
      <span class="percent">{Math.floor(percentage)}%</span>
    {/if}
  </div>
</div>

<style>
  .wrapper {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .label {
    font-size: 0.8rem;
    color: var(--foreground-alt);
  }

  .component {
    --progress-from: hsl(221, 83%, 58%);
    --progress-to: hsl(212, 92%, 66%);
    --progress-glow: hsla(215, 90%, 62%, 0.45);

    background-color: var(--muted);
    border: 1px solid var(--border-card);
    border-radius: 999px;
    position: relative;
    overflow: hidden;
    box-sizing: border-box;
    flex-shrink: 0;
  }

  .filled {
    height: 100%;
    background: linear-gradient(90deg, var(--progress-from), var(--progress-to));
    border-radius: 999px;
    box-shadow: 0 0 8px var(--progress-glow);
    transition:
      width 0.3s ease,
      background 0.3s ease;
  }

  .percent {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--foreground-alt);
    font-variant-numeric: tabular-nums;
    min-width: 3ch;
    text-align: right;
  }
</style>