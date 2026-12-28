<script>
    import Badge from "./Badge.svelte";

    const {
        left,
        right,
        lProps,
        rProps,
        rightBadge = false,
        rightMuted = false,
    } = $props();
</script>

<div class="spacedLabel">
    <span {...lProps}>{left}</span>
    {#if rightBadge}
        <Badge {...rProps}>{right}</Badge>
    {:else}
        <span
            style:color={rightMuted ? "var(--foreground-alt)" : undefined}
            {...rProps}
        >
            {right}
        </span>
    {/if}
</div>

<style>
    .spacedLabel {
        display: flex;
        flex-direction: row;
        justify-content: space-between;
    }

    span {
        font-size: 0.9rem;
        padding: 0;
    }
</style>
