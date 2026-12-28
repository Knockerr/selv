<script>
    import Icon from "$lib/components/Icon.svelte";
    import { pathDb } from "$lib/icons/pathDb";
    import { untrack } from "svelte";

    const { status } = $props();
    // Status is : current ; error ; finished ; skipped

    let indicatorColor = $state();
    let indicatorIcon = $state();
    let iconRotates = $state(false);

    $effect(() => {
        status;
        untrack(() => {
            switch (status) {
                case "current":
                    indicatorColor = "hsl(212, 80%, 40%)";
                    indicatorIcon = pathDb.arrowClockwiseBold;
                    iconRotates = true;
                    break;
                case "error":
                    indicatorColor = "hsl(0, 65%, 42%)";
                    indicatorIcon = pathDb.crossBold;
                    iconRotates = false;
                    break;
                case "skipped":
                    indicatorColor = "hsl(145, 60%, 30%)";
                    indicatorIcon = pathDb.caretDoubleRightBold;
                    iconRotates = false;
                    break;
                case "finished":
                    indicatorColor = "hsl(145, 60%, 30%)";
                    indicatorIcon = pathDb.checkBold;
                    iconRotates = false;
                    break;
                case "":
                    indicatorColor = "transparent";
                    indicatorIcon = "";
                    iconRotates = false;
                    break;
            }
        });
    });
</script>

<div
    class="stepIndicator"
    style:background-color={indicatorColor}
    class:rotating={iconRotates}
    style:border={status === "" ? "1px solid hsl(221, 83%, 62%)" : undefined}
>
    <Icon path={indicatorIcon} color="#000" size="13px" />
</div>

<style>
    .rotating {
        animation: rotate 1s linear infinite;
    }

    @keyframes rotate {
        to {
            transform: rotate(360deg);
        }
    }

    .stepIndicator {
        border-radius: 50%;
        margin-top: 5px;
        height: 19px;
        width: 19px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
</style>
