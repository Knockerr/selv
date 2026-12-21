<script>
  import { pathDb } from "$lib/icons/pathDb";
  import Icon from "./Icon.svelte";

  const { onclick = () => {}, children, ...others } = $props();
</script>

<div class="flex flex-col gap-1">
  <button class="component" {onclick}>
    <div class="iconContainer">
      <Icon path={pathDb.arrowLeft} size={16} color="white" />
    </div>
    <p>{@render children?.()}</p>
  </button>
</div>

<style>
  .component {
    background-color: transparent;
    border: 1px solid var(--border-input);
    border-radius: 20px;
    color: white;
    font-family: var(--robotoFont);
    font-size: 14px;
    padding: 6px 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
    transition:
      background-color 0.3s ease,
      transform 0.3s ease;
    position: relative;
    overflow: hidden;
  }

  .component::after {
    content: "";
    height: 125%;
    width: 125%;
    z-index: 999;
    position: absolute;
    background-color: transparent;
    transition: 0.3s ease all;
  }

  .component:hover::after {
    background-color: rgb(255, 255, 255, 0.1);
    cursor: pointer;
  }

  .component:disabled::after {
    background-color: rgb(0, 0, 0, 0.5);
    cursor: pointer;
  }
  .component:disabled {
    border: none;
  }

  .component:hover .iconContainer {
    transform: scale(1.03);
  }

  .component:hover p {
    transform: scale(1);
  }

  .component:active {
    transition: background-color 0s;
    background-color: rgb(255, 255, 255, 0.15);
  }

  .iconContainer {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    transition: transform 0.3s ease;
  }

  p,
  .iconContainer {
    margin: 0;
    font-size: 0.9rem;
  }
</style>
