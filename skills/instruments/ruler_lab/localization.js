(() => {

    let dictionary = {};
    let language = "en";

    const originals = new WeakMap();
    const attributes = new WeakMap();

    const normalize = value =>
        String(value).replace(/\s+/g, " ").trim();

    function translate(value) {

        const key = normalize(value);

        if (Object.prototype.hasOwnProperty.call(dictionary, key)) return dictionary[key];
        const patterns = [["True length: {length} mm. Calculate the apparent length, parallax error and worst-case rounding bound. Round answers to two decimal places.", "^True length: ([\\d.]+) mm\\. Calculate the apparent length, parallax error and worst-case rounding bound\\. Round answers to two decimal places\\.$", ["length"]], ["{correct} of {total} answers correct. Try again.", "^(\\d+) of (\\d+) answers correct\\. Try again\\.$", ["correct", "total"]], ["{correct} of 3 answers correct.", "^(\\d+) of 3 answers correct\\.$", ["correct"]], ["Completed: {count}", "^Completed: (\\d+)$", ["count"]], ["Attempts: {count}", "^Attempts: (\\d+)$", ["count"]]];
        for (const [template, pattern, names] of patterns) {
            const match = key.match(new RegExp(pattern));
            if (!match) continue;
            let result = dictionary[template] || template;
            names.forEach((name, i) => { result = result.replace('{' + name + '}', match[i+1]); });
            return result;
        }
        return value;
    }

    function translateNode(node) {

        const current = node.nodeValue;

        if (!current || !current.trim()) return;

        let record = originals.get(node);

        if (!record || current !== record.rendered) {
            record = {
                source: current,
                rendered: current
            };
        }

        const translated = translate(record.source);

        record.rendered = translated;
        originals.set(node, record);

        if (current !== translated) {
            node.nodeValue = translated;
        }
    }

    function translateAttributes(element) {

        const saved = attributes.get(element) || {};

        for (const name of [
            "placeholder", "title", "aria-label"
        ]) {

            const current = element.getAttribute(name);

            if (!current) continue;

            let record = saved[name];

            if (!record || current !== record.rendered) {
                record = {
                    source: current,
                    rendered: current
                };
            }

            const translated = translate(record.source);

            record.rendered = translated;
            saved[name] = record;

            if (current !== translated) {
                element.setAttribute(name, translated);
            }
        }

        attributes.set(element, saved);
    }

    function localize() {

        if (!document.body) return;

        const walker = document.createTreeWalker(
            document.body,
            NodeFilter.SHOW_TEXT
        );

        while (walker.nextNode()) {

            const node = walker.currentNode;
            const parent = node.parentElement;

            if (!parent) continue;

            if (parent.closest(
                "script, style, textarea, .katex, .hint-formula"
            )) continue;

            translateNode(node);
        }

        document.querySelectorAll(
            "[placeholder], [title], [aria-label]"
        ).forEach(translateAttributes);
    }

    let scheduled = false;

    function schedule() {

        if (scheduled) return;

        scheduled = true;

        requestAnimationFrame(() => {
            scheduled = false;
            localize();
        });
    }

    window.addEventListener("message", event => {

        if (event.source !== window.parent) return;

        if (event.data?.type !== "streamlit:render") return;

        const args = event.data.args || {};

        language = args.ui_language || "en";
        dictionary = args.translations || {};

        document.documentElement.lang = language;

        schedule();
    });

    function start() {

        const observer = new MutationObserver(schedule);

        observer.observe(document.body, {
            subtree: true,
            childList: true,
            characterData: true,
            attributes: true,
            attributeFilter: [
                "placeholder", "title", "aria-label"
            ]
        });

        schedule();
    }

    window.RulerLocale = {
        translate,
        refresh: schedule
    };

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", start);
    } else {
        start();
    }

})();
