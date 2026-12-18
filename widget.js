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

// Values inside each driver's input buckets, including true zero for Off.
const threeLevels = [0, 40, 70, 128];
const nova5 = [0, 16, 27, 38, 49, 60, 71, 82, 93, 104, 128];

function Slider({ title, minutes, levels, send }) {
    const [draft, setDraft] = window.DashHub.hooks.useState(null);
    const max = minutes ? 90 : levels ? levels.length - 1 : 128;
    const value = !draft ? t("headsetcontrol.off")
        : minutes ? t("headsetcontrol.minutes_short", { count: draft }) : String(draft);
    return html`<div class="headsetcontrol-slider">
        <output>${t("headsetcontrol.target", { value })}</output>
        <input type="range" min="0" max=${max} step="1" value=${draft ?? 0}
            aria-label=${title} aria-valuetext=${value}
            onInput=${e => setDraft(Number(e.currentTarget.value))} />
        <${Key} label=${title + " · " + t("headsetcontrol.apply") + " " + value}
            onPress=${() => send(levels ? levels[draft ?? 0] : draft ?? 0)}>
            ${t("headsetcontrol.apply")}
        <//>
    </div>`;
}

function registerControl(action, field, capability) {
    registerWidget(`headsetcontrol.${action}`, function Control({ w }) {
        const data = state.value.headsetcontrol ?? {};
        const title = t(`headsetcontrol.${action}_widget`);
        const send = value => run(w, `headsetcontrol.${action}`, { [field]: value });
        const mode = data.sidetone_mode;
        const lights = action === "lights";
        let body;
        if (!Array.isArray(data.capabilities)) {
            const reason = data.status === "setup" ? "setup_control"
                : ["multiple", "no_headset"].includes(data.status) ? data.status
                : data.status ? "unknown" : "waiting";
            body = t(`headsetcontrol.${reason}`);
        } else if (!data.capabilities.includes(capability)) {
            body = t("headsetcontrol.not_supported");
        } else if (lights || (action === "sidetone" && ["switch", "three"].includes(mode))) {
            const options = lights ? [false, true] : mode === "switch" ? [0, 128] : threeLevels;
            body = html`<div class="headsetcontrol-options">
                ${options.map((value, i) => {
                    const label = !i ? t("headsetcontrol.off") : options.length === 2 ? t("headsetcontrol.on") : i;
                    return html`<${Key} key=${i} label=${`${title} · ${label}`}
                        onPress=${() => send(value)}>${label}<//>`;
                })}
            </div>`;
        } else {
            body = html`<${Slider} key=${data.device + mode} title=${title} minutes=${action === "auto_off"}
                levels=${action === "sidetone" && mode === "nova5" ? nova5 : null} send=${send} />`;
        }
        return html`<div class="headsetcontrol-control"><strong>${title}</strong>${body}</div>`;
    });
}

registerControl("sidetone", "level", "CAP_SIDETONE");
registerControl("lights", "enabled", "CAP_LIGHTS");
registerControl("auto_off", "minutes", "CAP_INACTIVE_TIME");
