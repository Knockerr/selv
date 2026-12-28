<script>
    import StepIndicator from "./baseComponents/StepIndicator.svelte";

    const { status, children } = $props();
    // Status is : current ; error ; skipped ; finished ; none (empty quotation marks)
</script>

<div class="step">
    <div class="validationContainer">
        <StepIndicator {status} />
    </div>
    <div class="stepContent">
        {@render children?.()}
    </div>
</div>

<style>
    .step {
        display: flex;
        flex-direction: row;
    }

    .validationContainer {
        height: fit-content;
        width: 50px;
    }

    .stepContent{
        display: flex;
        flex-direction: column;
        gap: 10px;
        height: 100%;
        width: 100%;
    }
</style>
