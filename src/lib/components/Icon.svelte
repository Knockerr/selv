<script>
  const {
    path,
    color = "#ddd",
    size = "32",
    style,
    className = "",
    vb = "0 0 256 256",
    strokeWidth,
    onclick,
    ...others
  } = $props();
</script>

{#snippet svgContent()}
  <svg
    xmlns="http://w3.org"
    width={size}
    height={size}
    class={onclick ? "" : className}
    fill={color}
    style:stroke-width={strokeWidth}
    style={onclick ? undefined : style}
    viewBox={vb}
    {...onclick ? {} : others}
  >
    <path d={path}></path>
  </svg>
{/snippet}

{#if onclick}
  <button
    type="button"
    {onclick}
    class="inline-flex items-center justify-center bg-transparent border-0 p-0 cursor-pointer {className}"
    {style}
    {...others}
  >
    {@render svgContent()}
  </button>
{:else}
  {@render svgContent()}
{/if}
