const MENU_ID = "translate-darija";

chrome.runtime.onInstalled.addListener(() => {
    chrome.contextMenus.create({
        id: MENU_ID,
        title: "Translate to Darija",
        contexts: ["selection"]
    });
    // clicking the toolbar icon also opens the panel
    chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true });
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
    if (info.menuItemId !== MENU_ID) return;
    // open() must be called directly inside the user gesture, so call it before any await
    chrome.sidePanel.open({ tabId: tab.id });
    chrome.storage.session.set({ pending: { text: info.selectionText, ts: Date.now() } });
});