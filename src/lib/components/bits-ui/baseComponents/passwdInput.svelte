<script>
  import { pathDb } from "$lib/icons/pathDb";
  import Input from "./Input.svelte";

  let { value = $bindable(""), hidden = $bindable(true), ...others } = $props();

  const iconPath = $derived(hidden ? pathDb.eyeClosed : pathDb.eyeOpen);

</script>

<Input
  bind:value
  {iconPath}
  iconProps={{
    onclick: () => {
      hidden = !hidden;
    },
  }}
  password={hidden}
  {...others}
/>
