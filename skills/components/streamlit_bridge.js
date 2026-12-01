window.ScienceHubBridge = (() => {

    let ready = false;
    let args = {};
    let pending = null;
    let lastHeight = 0;
    let resizeFrame = null;

    function send(type, data = {}) {

        window.parent.postMessage({
            isStreamlitMessage: true,
            type,
            ...data
        }, "*");

    }

    function resize() {

        if (resizeFrame !== null) {
            cancelAnimationFrame(resizeFrame);
        }

        resizeFrame = requestAnimationFrame(() => {

            resizeFrame = null;

            const lab = document.querySelector(".lab");
            const element = lab || document.body;

            const rect = element.getBoundingClientRect();

            const height = Math.ceil(
                rect.bottom + window.scrollY
            ) + 16;

            if (height === lastHeight) return;

            lastHeight = height;

            send("streamlit:setFrameHeight", {
                height: height
            });

        });

    }

    function status(message, color) {

        const element =
            document.getElementById("observationStatus");

        if (element) {
            element.textContent = message;
            element.style.color = color;
        }

        resize();

    }

    window.addEventListener("message", event => {

        if (event.source !== window.parent) return;

        if (
            event.data?.type !== "streamlit:render"
        ) return;

        args = event.data.args || {};
        ready = true;

        const ack = args.ack;

        if (
            pending &&
            ack &&
            ack.id === pending.id
        ) {

            if (ack.ok) {

                pending = null;

                status(
                    "Observation saved.",
                    "#597B21"
                );

            } else {

                status(
                    ack.message || "Save failed. Retry.",
                    "#B45309"
                );

            }

        }

        const button =
            document.getElementById("recordObservation");

        if (button) {

            button.disabled = !!event.data.disabled;

            button.textContent = pending
                ? "Retry saving observation"
                : "Record observation";

        }

        resize();

    });

    function record(payload) {

        if (!ready) {

            status(
                "Laboratory is connecting...",
                "#687064"
            );

            return;

        }

        if (!pending) {

            pending = {
                id: crypto.randomUUID(),
                ...payload
            };

        }

        status("Saving observation...", "#687064");

        send("streamlit:setComponentValue", {
            value: {
                ...pending,
                request_id: crypto.randomUUID()
            },
            dataType: "json"
        });

    }

    function init() {

        send("streamlit:componentReady", {
            apiVersion: 1
        });

        const observer = new ResizeObserver(resize);

        const lab = document.querySelector(".lab");

        observer.observe(lab || document.body);

        window.addEventListener("load", resize);
        window.addEventListener("resize", resize);

        resize();

    }

    return {
        init,
        record,
        status,
        resize
    };

})();
