const canvas = document.getElementById("pendulumCanvas");
const ctx = canvas.getContext("2d");

let parameters = {
    length: 0.6,
    gravity: 9.81,
    initial_angle: 10,
    mass: 0.1
};

let theta = parameters.initial_angle * Math.PI / 180;
let omega = 0;

let running = false;
let timerRunning = false;

let elapsed = 0;
let timerStartedAt = 0;
let previousFrame = null;

let measurementId = 0;
let configurationId = null;
let pausedDuringMeasurement = false;


let accumulatedPhase = 0;
let previousPhase = null;
let completedCycles = 0;

function getPhase() {

    const frequency = Math.sqrt(
        parameters.gravity / parameters.length
    );

    return Math.atan2(
        -omega / frequency,
        theta
    );
}

function resetCycleCounter() {

    accumulatedPhase = 0;
    previousPhase = getPhase();
    completedCycles = 0;

    document.getElementById(
        "cycleDisplay"
    ).textContent = "0";
}

function updateCycleCounter() {

    if (!timerRunning || !running) {
        return;
    }

    const phase = getPhase();

    if (previousPhase === null) {
        previousPhase = phase;
        return;
    }

    let difference = phase - previousPhase;

    while (difference < -Math.PI) {
        difference += 2 * Math.PI;
    }

    while (difference > Math.PI) {
        difference -= 2 * Math.PI;
    }

    accumulatedPhase += difference;
    previousPhase = phase;

    completedCycles = Math.max(
        0,
        Math.floor(
            (accumulatedPhase + 1e-8)
            / (2 * Math.PI)
        )
    );

    document.getElementById(
        "cycleDisplay"
    ).textContent = completedCycles;
}

document.getElementById(
    "showCounter"
).onchange = function() {

    document.getElementById(
        "counterPanel"
    ).style.display =
        this.checked ? "block" : "none";
};

function acceleration(angle) {
    return -parameters.gravity
        / parameters.length
        * Math.sin(angle);
}

function integrate(dt) {

    const k1a = omega;
    const k1b = acceleration(theta);

    const k2a = omega + dt * k1b / 2;
    const k2b = acceleration(
        theta + dt * k1a / 2
    );

    const k3a = omega + dt * k2b / 2;
    const k3b = acceleration(
        theta + dt * k2a / 2
    );

    const k4a = omega + dt * k3b;
    const k4b = acceleration(
        theta + dt * k3a
    );

    theta += dt / 6 * (
        k1a + 2*k2a + 2*k3a + k4a
    );

    omega += dt / 6 * (
        k1b + 2*k2b + 2*k3b + k4b
    );
}

function resizeCanvas() {

    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;

    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;

    ctx.setTransform(
        dpr, 0, 0, dpr, 0, 0
    );

    draw();
}

function draw() {

    const width = canvas.clientWidth;
    const height = canvas.clientHeight;

    if (width < 60 || height < 80) {
        return;
    }

    ctx.clearRect(0, 0, width, height);

    const pivotX = width / 2;
    const pivotY = 35;

    const pixelsPerMeter = Math.min(
        (height - 75) / 1.2,
        (width - 50) / 2.4
    );

    const rodLength =
        Math.max(1, parameters.length * pixelsPerMeter);

    const bobX =
        pivotX + rodLength * Math.sin(theta);

    const bobY =
        pivotY + rodLength * Math.cos(theta);

    // Support
    ctx.fillStyle = "#64748b";

    ctx.fillRect(
        pivotX - 65,
        pivotY - 13,
        130,
        13
    );

    // Vertical reference line
    ctx.beginPath();
    ctx.setLineDash([5, 5]);
    ctx.strokeStyle = "#94a3b8";

    ctx.moveTo(pivotX, pivotY);
    ctx.lineTo(pivotX, height - 20);
    ctx.stroke();

    ctx.setLineDash([]);

    // Pendulum trajectory
    const amplitude =
        parameters.initial_angle * Math.PI / 180;

    ctx.beginPath();

    ctx.arc(
        pivotX,
        pivotY,
        rodLength,
        Math.PI / 2 - amplitude,
        Math.PI / 2 + amplitude
    );

    ctx.strokeStyle = "#cbd5e1";
    ctx.stroke();

    // String
    ctx.beginPath();
    ctx.moveTo(pivotX, pivotY);
    ctx.lineTo(bobX, bobY);

    ctx.lineWidth = 2;
    ctx.strokeStyle = "#334155";
    ctx.stroke();

    // Pivot
    ctx.beginPath();
    ctx.arc(pivotX, pivotY, 5, 0, 2*Math.PI);
    ctx.fillStyle = "#334155";
    ctx.fill();

    // Bob
    const radius = Math.min(
        22,
        12 + 6 * Math.cbrt(
            parameters.mass / 0.1
        )
    );

    ctx.beginPath();
    ctx.arc(bobX, bobY, radius, 0, 2*Math.PI);

    ctx.fillStyle = "#527da5";
    ctx.fill();

    ctx.strokeStyle = "#315676";
    ctx.stroke();

    // Length label
    ctx.font = "14px Arial";
    ctx.fillStyle = "#334155";

    ctx.fillText(
        `L = ${parameters.length.toFixed(2)} m`,
        15,
        24
    );
}

function currentTime() {

    if (!timerRunning) {
        return elapsed;
    }

    return elapsed +
        (performance.now() - timerStartedAt) / 1000;
}

function updateTimer() {

    document.getElementById(
        "timeDisplay"
    ).textContent =
        currentTime().toFixed(2) + " s";
}


function animate(timestamp) {

    const now = performance.now();

    if (previousFrame === null) {
        previousFrame = now;
    }

    const dt = Math.min(
        Math.max((now - previousFrame) / 1000, 0),
        0.05
    );

    previousFrame = now;

    if (running && dt > 0) {

        const steps = Math.max(
            1, Math.ceil(dt / 0.002)
        );

        for (let i = 0; i < steps; i++) {
            integrate(dt / steps);
            updateCycleCounter();
        }
    }

    draw();
    updateTimer();
}


function resetExperiment() {

    running = false;
    timerRunning = false;

    theta =
        parameters.initial_angle * Math.PI / 180;

    omega = 0;
    elapsed = 0;
    resetCycleCounter();
    pausedDuringMeasurement = false;

    document.getElementById(
        "status"
    ).textContent = "";

    updateTimer();
    draw();
}

document.getElementById("release").onclick = () => {
    previousFrame = performance.now();
    running = true;
    document.getElementById("status").textContent =
        "Pendulum running";
};

document.getElementById("pause").onclick = () => {

    running = false;

    if (timerRunning) {
        pausedDuringMeasurement = true;
    }
};

document.getElementById("reset").onclick =
    resetExperiment;


document.getElementById("startTimer").onclick = () => {

    const status = document.getElementById("status");

    if (timerRunning) {
        return;
    }

    if (!running) {

        status.textContent =
            "Release the pendulum first.";

        return;
    }

    elapsed = 0;
    pausedDuringMeasurement = false;

    resetCycleCounter();

    timerStartedAt = performance.now();
    timerRunning = true;

    status.textContent = "Measurement in progress.";

    updateTimer();
};

document.getElementById("stopTimer").onclick = () => {

    if (timerRunning) {
        elapsed = currentTime();
        timerRunning = false;
    }
};

document.getElementById("resetTimer").onclick = () => {

    timerRunning = false;
    elapsed = 0;
    resetCycleCounter();
    pausedDuringMeasurement = false;

    updateTimer();
};

function sendMessage(type, data = {}) {

    window.parent.postMessage({
        isStreamlitMessage: true,
        type: type,
        ...data
    }, "*");
}


document.getElementById("record").onclick = () => {

    const status = document.getElementById("status");

    const oscillations = Number(
        document.getElementById("oscillations").value
    );

    if (timerRunning || elapsed <= 0) {
        status.textContent = "Stop the stopwatch first.";
        return;
    }

    if (pausedDuringMeasurement) {
        status.textContent = "Repeat uninterrupted measurement.";
        return;
    }

    if (!Number.isInteger(oscillations)
        || oscillations < 1
        || oscillations > 100) {
        status.textContent = "Invalid oscillation count.";
        return;
    }

    const payload = {
        event_id: String(Date.now()) + "-" + (++measurementId),
        configuration_id: configurationId,
        length: parameters.length,
        initial_angle: parameters.initial_angle,
        mass: parameters.mass,
        gravity: parameters.gravity,
        oscillations: oscillations,
        observed_oscillations: completedCycles,
        assisted_counting: document.getElementById("showCounter").checked,
        measured_time: Number(elapsed.toFixed(2))
    };

    console.log("Sending measurement:", payload);

    window.parent.postMessage({
        isStreamlitMessage: true,
        type: "streamlit:setComponentValue",
        value: payload,
        dataType: "json"
    }, "*");

    status.textContent = "Sent: " + payload.measured_time + " s";
};

window.addEventListener("message", event => {

    if (
        event.source !== window.parent
        || event.data.type !== "streamlit:render"
    ) {
        return;
    }

    const args = event.data.args || {};

    if (
        args.configuration_id !== configurationId
    ) {

        configurationId = args.configuration_id;

        parameters = {
            length: Number(args.length ?? 0.6),
            gravity: Number(args.gravity ?? 9.81),
            initial_angle: Number(
                args.initial_angle ?? 10
            ),
            mass: Number(args.mass ?? 0.1)
        };

        resetExperiment();
    }

    document.getElementById(
        "lengthDisplay"
    ).textContent =
        `Length: ${parameters.length.toFixed(2)} m`;

    document.getElementById(
        "angleDisplay"
    ).textContent =
        `Angle: ${parameters.initial_angle}°`;

    document.getElementById(
        "massDisplay"
    ).textContent =
        `Mass: ${parameters.mass.toFixed(2)} kg`;

    sendMessage("streamlit:setFrameHeight", {
        height: document.body.scrollHeight + 10
    });
});

window.addEventListener("resize", resizeCanvas);

new ResizeObserver(() => {

    sendMessage("streamlit:setFrameHeight", {
        height: document.body.scrollHeight + 10
    });

}).observe(document.body);

sendMessage("streamlit:componentReady", {
    apiVersion: 1
});

resizeCanvas();
setInterval(animate, 16);
