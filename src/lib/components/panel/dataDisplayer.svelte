<script>
  const { stat, value = $bindable(), unit = "" } = $props();
  // value and unit can be given as a single parameter or as an array
</script>

<div class="component">
  <div class="label">{stat}</div>
  {#if value || value === 0}
    <div class="displayer">
      {#if typeof value === "object"}
        {#each value as val, i}
          <p class="value">{val ?? "--"}</p>
          <span class="unit">{unit[i]}</span>
        {/each}
      {:else}
        <p class="value">{value ?? "--"}</p>
        <span class="unit">{unit}</span>
      {/if}
    </div>
  {/if}
</div>

<style>
  .component {
    height: 80px;
    width: 100%;
    border: 1px solid #ffffff5e;
    border-radius: 10px;
    background-color: rgba(255, 255, 255, 0.1);
    display: flex;
    flex-direction: column;
    justify-content: center;
    color: whitesmoke;
    padding: 10px;
    box-sizing: border-box;
    gap: 12px;
  }

  .label {
    color: rgba(255, 255, 255, 0.712);
    margin: 0;
    padding: 0;
    font-weight: 400;
    font-family: var(--funnelFont);
    font-size: 0.8rem;
    margin-left: 5px;
  }

  .displayer {
    display: flex;
    flex-direction: row;
    align-items: self-end;
    height: fit-content;
  }

  .value {
    padding: 0;
    margin: 0;
    font-weight: 400;
    font-family: sans-serif;
    font-size: 1.3rem;
    font-family: var(--zainFont);
    margin-left: 6px;
    line-height: 1;
  }

  .unit {
    color: rgba(255, 255, 255, 0.6);
    margin: 0;
    padding: 0;
    font-weight: 300;
    font-family: var(--funnelFont);
    font-size: 1rem;
    margin-left: 5px;
  }
</style>
