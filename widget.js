const { html, state, registerWidget, run, Key, t } = window.DashHub;

function Battery({ w }) {
    const headset = state.value.headsetcontrol ?? {};
    const percent = headset.battery_percent;
    const hasLevel = Number.isInteger(percent);
    const status = headset.message || t(`headsetcontrol.${headset.status ?? "waiting"}`);
    const detail = headset.status === "available" ? headset.device || status : status;
    const name = headset.device || t("headsetcontrol.battery");
    const reading = hasLevel ? `${percent}%` : "—";
    return html`
        <${Key} class="headsetcontrol-tile" onPress=${() => run(w, "headsetcontrol.read_battery", {})}
            label=${`${name} · ${hasLevel ? reading + " · " : ""}${status} · ${t("headsetcontrol.refresh")}`}>
            <span class="headsetcontrol-reading">${reading}</span>
            <span class="headsetcontrol-detail" title=${headset.device && detail !== headset.device
                ? `${headset.device} · ${detail}` : detail}>${detail}</span>
            ${hasLevel && html`<span class="headsetcontrol-meter" aria-hidden="true">
                <span class=${percent <= 15 && !headset.charging ? "low" : ""} style=${{ width: `${percent}%` }}></span>
            </span>`}
        <//>
    `;
}

registerWidget("headsetcontrol.battery", Battery);
