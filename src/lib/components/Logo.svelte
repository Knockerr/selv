<script>
  import logo from "$lib/assets/Symbol spaced - dark.svg";
  import logoFull from "$lib/assets/Logo full - dark.svg";

  const { width, height, full = false, onclick = () => {} } = $props();
  // Must provide at least one
</script>

<button {onclick}>
  {#if full}
    <img
      src={logoFull}
      alt="Selv logo"
      id="logo"
      style:width={width ? width : "auto"}
      style:height={height ? height : "auto"}
    />
  {:else}
    <img
      src={logo}
      alt="Selv logo"
      id="logo"
      style:width={width ? width : "auto"}
      style:height={height ? height : "auto"}
    />
  {/if}
</button>

<style>
  button {
    background-color: transparent;
    border: none;
    outline: none;
  }

  button:hover {
    cursor: pointer;
  }
</style>
