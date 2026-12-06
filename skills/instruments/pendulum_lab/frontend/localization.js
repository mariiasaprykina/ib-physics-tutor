window.PENDULUM_LOCALES = {
    en: {
        release: "Release pendulum",
        pause: "Pause",
        reset: "Reset",
        stopwatch: "Stopwatch",
        startTimer: "Start",
        stopTimer: "Stop",
        resetTimer: "Reset",
        record: "Record measurement",
        oscillations: "Oscillations",
        length: "Length",
        angle: "Angle",
        mass: "Mass",
        running: "Pendulum running",
        releaseFirst: "Release the pendulum first.",
        measuring: "Measurement in progress.",
        stopFirst: "Stop the stopwatch first.",
        repeat: "Repeat uninterrupted measurement.",
        invalidCount: "Invalid oscillation count.",
        sent: "Sent"
    },

    sk: {
        release: "Uvoľniť kyvadlo",
        pause: "Pozastaviť",
        reset: "Resetovať",
        stopwatch: "Stopky",
        startTimer: "Spustiť",
        stopTimer: "Zastaviť",
        resetTimer: "Vynulovať",
        record: "Zaznamenať meranie",
        oscillations: "Kmity",
        length: "Dĺžka",
        angle: "Uhol",
        mass: "Hmotnosť",
        running: "Kyvadlo kmitá",
        releaseFirst: "Najprv uvoľni kyvadlo.",
        measuring: "Prebieha meranie.",
        stopFirst: "Najprv zastav stopky.",
        repeat: "Zopakuj meranie bez prerušenia.",
        invalidCount: "Neplatný počet kmitov.",
        sent: "Odoslané"
    },

    uk: {
        release: "Відпустити маятник",
        pause: "Призупинити",
        reset: "Скинути",
        stopwatch: "Секундомір",
        startTimer: "Запустити",
        stopTimer: "Зупинити",
        resetTimer: "Обнулити",
        record: "Записати вимірювання",
        oscillations: "Коливання",
        length: "Довжина",
        angle: "Кут",
        mass: "Маса",
        running: "Маятник коливається",
        releaseFirst: "Спочатку відпусти маятник.",
        measuring: "Триває вимірювання.",
        stopFirst: "Спочатку зупини секундомір.",
        repeat: "Повтори вимірювання без переривання.",
        invalidCount: "Некоректна кількість коливань.",
        sent: "Надіслано"
    },

    ru: {
        release: "Отпустить маятник",
        pause: "Приостановить",
        reset: "Сбросить",
        stopwatch: "Секундомер",
        startTimer: "Запустить",
        stopTimer: "Остановить",
        resetTimer: "Обнулить",
        record: "Записать измерение",
        oscillations: "Колебания",
        length: "Длина",
        angle: "Угол",
        mass: "Масса",
        running: "Маятник колеблется",
        releaseFirst: "Сначала отпусти маятник.",
        measuring: "Выполняется измерение.",
        stopFirst: "Сначала останови секундомер.",
        repeat: "Повтори измерение без прерывания.",
        invalidCount: "Некорректное число колебаний.",
        sent: "Отправлено"
    }
};

const PENDULUM_EXTRA_LOCALES = {
    en: {
        title: "Simple Pendulum",
        subtitle: "Virtual physics laboratory",
        assistedCounting: "Assisted counting",
        completeOscillations: "Complete oscillations",
        measuredOscillations: "Number of oscillations measured",
        pause: "Pause motion",
        resetTimer: "Reset timer"
    },
    sk: {
        title: "Matematické kyvadlo",
        subtitle: "Virtuálne fyzikálne laboratórium",
        assistedCounting: "Automatické počítanie kmitov",
        completeOscillations: "Úplné kmity",
        measuredOscillations: "Počet meraných kmitov",
        pause: "Pozastaviť pohyb",
        resetTimer: "Vynulovať stopky"
    },
    uk: {
        title: "Математичний маятник",
        subtitle: "Віртуальна фізична лабораторія",
        assistedCounting: "Автоматичний підрахунок коливань",
        completeOscillations: "Повні коливання",
        measuredOscillations: "Кількість виміряних коливань",
        pause: "Призупинити рух",
        resetTimer: "Обнулити секундомір"
    },
    ru: {
        title: "Математический маятник",
        subtitle: "Виртуальная физическая лаборатория",
        assistedCounting: "Автоматический подсчёт колебаний",
        completeOscillations: "Полные колебания",
        measuredOscillations: "Количество измеренных колебаний",
        pause: "Приостановить движение",
        resetTimer: "Обнулить секундомер"
    }
};

for (const language of Object.keys(PENDULUM_EXTRA_LOCALES)) {
    Object.assign(
        window.PENDULUM_LOCALES[language],
        PENDULUM_EXTRA_LOCALES[language]
    );
}

let pendulumLanguage = "en";
let pendulumStatusKey = null;
let pendulumStatusSuffix = "";

function pendulumText(key) {

    const dictionary =
        window.PENDULUM_LOCALES[pendulumLanguage]
        || window.PENDULUM_LOCALES.en;

    return dictionary[key]
        ?? window.PENDULUM_LOCALES.en[key]
        ?? key;
}

function setPendulumStatus(key, suffix = "") {

    pendulumStatusKey = key;
    pendulumStatusSuffix = suffix;

    const status = document.getElementById("status");

    if (status) {
        status.textContent = key
            ? pendulumText(key) + suffix
            : "";
    }
}

function applyPendulumLanguage(language) {

    pendulumLanguage =
        Object.hasOwn(window.PENDULUM_LOCALES, language)
            ? language
            : "en";

    document.documentElement.lang = pendulumLanguage;

    const elements = {
        ".heading h2": "title",
        ".heading p": "subtitle",
        "#release": "release",
        "#pause": "pause",
        "#reset": "reset",
        ".stopwatch .label": "stopwatch",
        "#startTimer": "startTimer",
        "#stopTimer": "stopTimer",
        "#resetTimer": "resetTimer",
        "#record": "record",
        "#counterPanel p": "completeOscillations",
        'label[for="oscillations"]': "measuredOscillations",
        "#assistedCountingText": "assistedCounting"
    };

    for (const [selector, key] of Object.entries(elements)) {

        const element = document.querySelector(selector);

        if (element) {
            element.textContent = pendulumText(key);
        }
    }

    setPendulumStatus(
        pendulumStatusKey,
        pendulumStatusSuffix
    );
}
