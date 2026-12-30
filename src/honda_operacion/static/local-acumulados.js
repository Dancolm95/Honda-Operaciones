(() => {
  const contenedor = document.getElementById("acumulados-local");
  if (!contenedor || !window.echarts) return;

  const datos = JSON.parse(document.getElementById("datos-acumulados-local").textContent);
  const grafico = echarts.init(contenedor, null, { renderer: "svg" });
  grafico.setOption({
    animation: false,
    color: ["#135e55", "#2565db"],
    legend: { top: 0, data: datos.series.map(serie => serie.name) },
    tooltip: { trigger: "axis", valueFormatter: valor => valor == null ? "sin carga" : valor },
    grid: { left: 65, right: 25, top: 45, bottom: 85 },
    xAxis: { type: "category", data: datos.horas, boundaryGap: false },
    yAxis: { type: "value", name: "Líneas acumuladas", min: 0, minInterval: 1 },
    dataZoom: [{ type: "slider", filterMode: "none" }, { type: "inside", filterMode: "none" }],
    series: datos.series.map(serie => ({
      ...serie, type: "line", connectNulls: false, showSymbol: true, symbolSize: 8,
    })),
  });
  new ResizeObserver(() => grafico.resize()).observe(contenedor);
})();
