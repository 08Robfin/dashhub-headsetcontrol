const { html, state, registerWidget, run, Key, openSheet, t } = window.DashHub;

function Help({ w, close }) {
    const headset = state.value.headsetcontrol ?? {};
    const retry = () => {
        run(w, "headsetcontrol.read_battery", {});
        close();
    };
    return html`<div class="sheet-body headsetcontrol-help">
        <h2 class="sheet-title">${headset.message || t(`headsetcontrol.${headset.status ?? "waiting"}`)}</h2>
        ${headset.message && html`<p>${t("headsetcontrol.instructions")}</p>
            <code>https://github.com/Sapd/HeadsetControl/releases</code>`}
        <p>${t("headsetcontrol.check")}</p>
        <code>headsetcontrol -b -o json</code>
        <${Key} class="headsetcontrol-retry" label=${t("headsetcontrol.retry")} onPress=${retry}>
            ${t("headsetcontrol.retry")}
        <//>
    </div>`;
}

function Battery({ w }) {
    const headset = state.value.headsetcontrol ?? {};
    const percent = headset.battery_percent;
    const hasLevel = Number.isInteger(percent);
    const status = t(`headsetcontrol.${headset.status ?? "waiting"}`);
    const needsHelp = !hasLevel && !headset.charging && !!headset.status;
    const reading = hasLevel ? `${percent}%` : status;
    const detail = needsHelp ? t("headsetcontrol.help")
        : headset.charging && hasLevel ? status : headset.device || t("headsetcontrol.battery");
    const press = needsHelp ? () => openSheet(Help, { w }) : () => run(w, "headsetcontrol.read_battery", {});
    return html`
        <${Key} class="headsetcontrol-tile" onPress=${press}
            label=${[headset.device, reading, needsHelp ? headset.message : status,
                t(needsHelp ? "headsetcontrol.help" : "headsetcontrol.refresh")].filter(Boolean).join(" · ")}>
            <span class=${hasLevel ? "headsetcontrol-reading" : "headsetcontrol-status"}>${reading}</span>
            <span class="headsetcontrol-detail" title=${headset.message || detail}>${detail}</span>
            ${hasLevel && html`<span class="headsetcontrol-meter" aria-hidden="true">
                <span class=${percent <= 15 && !headset.charging ? "low" : ""} style=${{ width: `${percent}%` }}></span>
            </span>`}
        <//>
    `;
}

registerWidget("headsetcontrol.battery", Battery);

function registerControl(action, field, values) {
    registerWidget(`headsetcontrol.${action}`, function Control({ w }) {
        const presets = values.map(value => {
            if (!value) return [value, t("headsetcontrol.off")];
            if (value === true) return [value, t("headsetcontrol.on")];
            return [value, field === "minutes" ? t("headsetcontrol.minutes_short", { count: value }) : String(value)];
        });
        const title = t(`headsetcontrol.${action}_widget`);
        return html`<div class="headsetcontrol-control">
            <strong>${title}</strong>
            <div class="headsetcontrol-options">
                ${presets.map(([value, label]) => html`
                    <${Key} key=${String(value)} label=${`${title} · ${label}`}
                        onPress=${() => run(w, `headsetcontrol.${action}`, { [field]: value })}>
                        ${label}
                    <//>`)}
            </div>
        </div>`;
    });
}

registerControl("sidetone", "level", [0, 64, 128]);
registerControl("lights", "enabled", [false, true]);
registerControl("auto_off", "minutes", [0, 15, 30]);
