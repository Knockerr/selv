<script>
  const {
    consoleWs,
    consoleContent = $bindable(""),
    uuid,
    emptyMessage = "",
  } = $props();

  let currentCommand = $state("");
  let textareaEl = $state();
  let isPinnedToBottom = $state(true);
  const bottomLimit = 30;

  function handleScroll() {
    if (!textareaEl) return;
    const { scrollTop, scrollHeight, clientHeight } = textareaEl;
    isPinnedToBottom = scrollHeight - scrollTop - clientHeight < bottomLimit;
  }

  $effect(() => {
    consoleContent;
    if (isPinnedToBottom && textareaEl) {
      requestAnimationFrame(() => {
        textareaEl.scrollTop = textareaEl.scrollHeight;
      });
    }
  });

  async function sendCommand() {
    if (consoleWs) consoleWs.send(currentCommand);
    else console.warn("Console Ws is not binded");
  }

  function handleKeydown(e) {
    if (e.key !== "Enter") return;
    sendCommand();
    currentCommand = "";
  }
</script>

<div class="component">
  <div class="console">
    {#if consoleContent}
      <textarea
        bind:this={textareaEl}
        onscroll={handleScroll}
        id="consoleContent"
        class="consoleContent"
        spellcheck="false"
        readonly>{consoleContent}</textarea
      >
    {:else}
      <div class="emptyContainer">
        <span class="emptyText">
          {emptyMessage}
        </span>
      </div>
    {/if}
  </div>
  <div class="sendCommandLine">
    <input
      type="text"
      class="commandTextInput"
      id="commandTextInput"
      placeholder="Commande.."
      bind:value={currentCommand}
      onkeydown={handleKeydown}
    />
    <button
      class="sendCommandButton"
      id="sendCommandButton"
      onclick={() => {
        sendCommand();
        currentCommand = "";
      }}
    >
      SEND
    </button>
  </div>
</div>

<style>
  .component {
    --accent: #6e41e2;
    --accent-hover: #8151f8;
    display: flex;
    flex-direction: column;
    align-items: center;
    height: 80%;
    width: 70%;
    max-width: 900px;
    max-height: 650px;
    box-shadow: 0 0 2px var(--dark-10);
    border-radius: 10px;
    flex: 1;
  }

  .console {
    width: 100%;
    height: 100%;
    background-color: var(--background-dark);
    border: 2px solid var(--border-input);
    border-radius: 10px 10px 0 0;
    border-bottom: none;
    padding: 10px;
    box-sizing: border-box;
    overflow: hidden;
  }

  .consoleContent {
    width: 100%;
    height: 100%;
    outline: none;
    border: none;
    box-sizing: border-box;
    padding: 5px;
    font-size: 0.85rem;
    letter-spacing: 0.3px;
    font-weight: 200;
    font-family: "Open Sans", sans-serif;
    background-color: transparent;
    cursor: default;
    color: var(--foreground);
    resize: none;
  }

  .sendCommandLine {
    display: flex;
    width: 100%;
    box-sizing: border-box;
  }

  .commandTextInput {
    flex: 1;
    outline: none;
    border: 2px solid var(--border-input);
    height: 25px;
    padding: 10px;
    box-sizing: border-box;
    background-color: var(--background-dark);
    color: var(--foreground);
    border-bottom-left-radius: 10px;
    font-family: "Open Sans", sans-serif;
    transition: border-color 0.2s ease;
  }

  .commandTextInput:focus {
    border-color: var(--border-input-hover);
  }

  .sendCommandButton {
    height: 100%;
    width: 70px;
    background-color: var(--muted);
    color: var(--foreground);
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid var(--border-input);
    border-left: none;
    border-top: none;
    border-bottom-right-radius: 10px;
    cursor: pointer;
    font-family: "Open Sans", sans-serif;
    font-weight: 600;
    transition:
      background-color 0.2s ease,
      border-color 0.2s ease;
  }

  .sendCommandButton:hover {
    background-color: var(--accent);
    border-color: var(--accent);
  }

  .sendCommandButton:active {
    transition: background-color 0s;
    background-color: var(--accent-hover);
  }

  .emptyContainer{
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .emptyText {
    font-size: 1rem;
    color: var(--foreground-alt);
  }

    @media (max-width: 1225px) {
    .component {
      width: 90%;
    }


  }

  @media (max-height: 700px) {
    .component{
      height: 90%;
    }
  }
</style>
