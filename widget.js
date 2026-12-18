const { html, state, registerWidget, run, Key, Icon, Bar, openSheet, t } = window.DashHub;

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
            ${hasLevel ? html`<div class="bars headsetcontrol-battery">
                <div class="headsetcontrol-heading">
                    <${Icon} name=${headset.charging ? "battery-charging" : "headphones"} size=${22} />
                    ${detail}
                </div>
                <${Bar} label=${t("headsetcontrol.available")} text=${reading} ratio=${percent / 100}
                    alert=${percent <= 15 && !headset.charging ? 0 : 2} />
            </div>` : html`<strong>${reading}</strong><span>${detail}</span>`}
        <//>
    `;
}

registerWidget("headsetcontrol.battery", Battery);

function Slider({ w, title, minutes, levels, send, current, reading }) {
    const { useState, useRef, useEffect } = window.DashHub.hooks;
    const [draft, setDraft] = useState(null);
    const timer = useRef();
    const keyboard = useRef(false);
    useEffect(() => () => clearTimeout(timer.current), []);
    const max = minutes ? 90 : levels ? levels.length - 1 : 128;
    const value = draft ?? current ?? 0;
    const amount = draft === null && current == null ? t("headsetcontrol.adjust")
        : !value ? t("headsetcontrol.off")
        : minutes ? t("headsetcontrol.minutes_short", { count: value }) : String(value);
    const label = draft !== null ? t("headsetcontrol.requested", { amount })
        : reading ? t("headsetcontrol.current", { reading }) : amount;
    function commit(event) {
        const index = Number(event.currentTarget.value);
        const apply = () => send(levels ? levels[index] : index);
        clearTimeout(timer.current);
        if (keyboard.current) timer.current = setTimeout(apply, 250);
        else apply();
    }
    const design = w.design || "fill";
    const vertical = w.direction === "v" || (w.direction !== "h" && w.h >= w.w);
    const icon = w.icon || (minutes ? "timer" : "mic");
    const rail = design !== "fill";
    const fill = `${100 * value / max}%`;
    const classes = ["slider", vertical ? "v" : "h", rail ? `rail d-${design}` : "", "headsetcontrol-slider"];
    return html`<div data-noswipe class=${classes.join(" ")} style=${{ "--v": fill }}>
        ${rail ? html`<div class="slider-rail"><i class="slider-rail-fill"></i><i class="slider-knob"></i></div>`
            : html`<div class="slider-fill" style=${vertical ? { height: fill } : { width: fill }}></div>`}
        ${design === "glass" && html`<span class="slider-ico"><${Icon} name=${icon} size=${22} /></span>`}
        <span class="slider-tap"><${Icon} name=${icon} size=${24} /></span>
        <span class="slider-label">${title}</span>
        ${w.showValue !== false && html`<span class="slider-pct">${rail || vertical ? amount : label}</span>`}
        <input type="range" min="0" max=${max} step="1" value=${value}
            aria-label=${title} aria-valuetext=${label}
            onPointerDown=${() => { keyboard.current = false; }}
            onKeyDown=${() => { keyboard.current = true; }}
            onInput=${e => setDraft(Number(e.currentTarget.value))}
            onChange=${commit} />
    </div>`;
}

function registerControl(action, field, capability) {
    registerWidget(`headsetcontrol.${action}`, function Control({ w }) {
        const data = state.value.headsetcontrol ?? {};
        const title = w.label || t(`headsetcontrol.${action}_widget`);
        const send = value => run(w, `headsetcontrol.${action}`, { [field]: value });
        const tone = action === "sidetone" ? data.sidetone : null;
        const options = action === "lights" ? [false, true]
            : tone?.levels?.length <= 4 ? tone.levels : null;
        let body;
        let reading;
        if (!Array.isArray(data.capabilities)) {
            const reason = data.status === "setup" ? "setup_control"
                : ["multiple", "no_headset"].includes(data.status) ? data.status
                : data.status ? "unknown" : "waiting";
            body = t(`headsetcontrol.${reason}`);
        } else if (!data.capabilities.includes(capability)) {
            body = t("headsetcontrol.not_supported");
        } else {
            if (tone?.current != null) reading = tone.name;
            const current = tone?.current == null ? null : !tone.levels ? tone.current
                : tone.levels.reduce((best, n, i) => Math.abs(n - tone.current) <
                    Math.abs(tone.levels[best] - tone.current) ? i : best, 0);
            if (current != null && !reading) {
                reading = tone.mode === "poly" ? t("headsetcontrol." + ["low", "medium", "high"][current])
                    : !current ? t("headsetcontrol.off") : options?.length === 2 ? t("headsetcontrol.on") : String(current);
            }
            if (!options) {
                return html`<${Slider} key=${JSON.stringify([data.device, tone?.levels, current])}
                    title=${title} minutes=${action === "auto_off"} current=${current}
                    w=${w} reading=${reading} levels=${tone?.levels} send=${send} />`;
            }
            body = html`<div class="headsetcontrol-options">
                ${options.map((value, i) => {
                    const label = tone?.mode === "poly" ? t("headsetcontrol." + ["low", "medium", "high"][i])
                        : !i ? t("headsetcontrol.off") : options.length === 2 ? t("headsetcontrol.on") : i;
                    return html`<${Key} key=${i} label=${`${title} · ${label}`}
                        active=${current === i} onPress=${() => send(value)}>
                        ${options.length === 2 && html`<${Icon} size=${24}
                            name=${tone ? (i ? "mic" : "mic-off") : (i ? "lightbulb" : "power")} />`}
                        <span class="key-label">${label}</span>
                    <//>`;
                })}
            </div>`;
        }
        return html`<div class="headsetcontrol-control"><strong>${title}
            ${options && reading && html`<small> · ${t("headsetcontrol.current", { reading })}</small>`}
            </strong>${body}</div>`;
    });
}

registerControl("sidetone", "level", "CAP_SIDETONE");
registerControl("lights", "enabled", "CAP_LIGHTS");
registerControl("auto_off", "minutes", "CAP_INACTIVE_TIME");
