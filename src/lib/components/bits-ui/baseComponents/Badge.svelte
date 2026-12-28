<script>
	const { color, children } = $props();
</script>

<div class="badge" style:background-color={color}>
	{@render children?.()}
</div>

<style>
	.badge {
		display: flex;
		align-items: center;
		justify-content: center;
		color: var(--foreground);
		width: fit-content;
		border: 1px solid #eee5;
		padding: 2px 10px;
		border-radius: 999px;
		font-size: 0.8rem;
		font-weight: 500;
	}
</style>