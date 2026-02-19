let chart;

// Subir archivo CSV
async function uploadFile() {
    const fileInput = document.getElementById("fileInput");
    if (!fileInput.files.length) {
        alert("Por favor selecciona un archivo CSV");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    const response = await fetch("/upload", {
        method: "POST",
        body: formData
    });

    const result = await response.json();
    alert(result.message);
}

// Analizar productos (Alta/Baja Demanda)
async function analizar(tipo) {
    const temporada = document.getElementById("temporadaSelect").value;
    let url = `/analizar/${tipo}`;
    if (temporada) url += `?temporada=${temporada}`;

    const response = await fetch(url);
    const data = await response.json();

    let label = "";
    let color = "";

    if (tipo === "alta") {
        label = temporada ? `Productos más comprados en ${temporada}` : "Productos más comprados";
        color = "rgba(25, 135, 84, 0.7)";
    } else if (tipo === "baja") {
        label = temporada ? `Productos menos comprados en ${temporada}` : "Productos menos comprados";
        color = "rgba(255, 193, 7, 0.7)";
    }

    mostrarResultados(data);
    crearGrafico(data, label, color);
}

// Mostrar resultados en lista
function mostrarResultados(data) {
    const container = document.getElementById("resultados");
    if (!data || data.length === 0) {
        container.innerHTML = "<p>No hay datos para mostrar</p>";
        return;
    }

    let html = "<ul class='list-group'>";
    data.forEach(item => {
        html += `<li class="list-group-item">${item.producto} - ${item.valor}</li>`;
    });
    html += "</ul>";
    container.innerHTML = html;
}

// Crear gráfico de barras
function crearGrafico(data, label, color) {
    const ctx = document.getElementById("salesChart");

    if (chart) chart.destroy();

    chart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: data.map(item => item.producto),
            datasets: [{
                label: label,
                data: data.map(item => item.valor),
                backgroundColor: color
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: true }, tooltip: { mode: 'index', intersect: false } },
            scales: { y: { beginAtZero: true } }
        }
    });
}

// ------------------------
// Nuevo: Analizar por período
// ------------------------
async function analizarPeriodo() {
    const temporada = document.getElementById("temporadaSelect").value;
    const periodo = document.getElementById("periodoSelect").value;

    let url = `/analizar_periodo?periodo=${periodo}`;
    if (temporada) url += `&temporada=${temporada}`;

    const response = await fetch(url);
    const data = await response.json();

    if (!data || data.length === 0) {
        alert("No hay datos para el período seleccionado");
        return;
    }

    const ctx = document.getElementById("salesChart");
    if (chart) chart.destroy();

    chart = new Chart(ctx, {
        type: "line",
        data: {
            labels: data.map(d => d.periodo),
            datasets: [{
                label: "Ventas por período",
                data: data.map(d => d.total_venta),
                fill: true,
                backgroundColor: "rgba(54, 162, 235, 0.2)",
                borderColor: "rgba(54, 162, 235, 1)",
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: true }, tooltip: { mode: 'index', intersect: false } },
            scales: { y: { beginAtZero: true } }
        }
    });

    // Limpiar resultados de productos
    document.getElementById("resultados").innerHTML = "";
}