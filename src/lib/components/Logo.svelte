<script>
  import logo from "$lib/assets/Symbol spaced - dark.svg";

  const { width, height, onclick = () => {} } = $props();
  // Must provide at least one
</script>

<button {onclick}>
  <img
    src={logo}
    alt="Selv logo"
    id="logo"
    style:width={width ? width : "auto"}
    style:height={height ? height : "auto"}
  />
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
