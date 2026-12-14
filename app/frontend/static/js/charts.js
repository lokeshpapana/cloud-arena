/**
 * CloudArena Native Lightweight Chart Engine
 * Completely offline, zero external dependencies, renders high-DPI Canvas charts.
 */
const CloudCharts = {
    renderBarChart(containerId, data, options = {}) {
        const container = document.getElementById(containerId);
        if (!container) return;
        if (!data || data.length === 0) {
            container.innerHTML = '<div class="empty-state">No experiment data to chart yet.</div>';
            return;
        }

        const title = options.title || "";
        const valueKey = options.valueKey || "total_time_ms";
        const labelKey = options.labelKey || "technique";
        const unit = options.unit || "ms";
        const color = options.color || "#38bdf8";

        let maxVal = Math.max(...data.map(d => d[valueKey] || 0), 1);

        let html = `<div style="display: flex; flex-direction: column; gap: 0.6rem; width: 100%;">`;
        data.forEach(item => {
            const val = item[valueKey] || 0;
            const pct = Math.max(2, Math.min(100, (val / maxVal) * 100));
            const isBest = item.is_best ? 'style="color: #4ade80; font-weight: bold;"' : '';
            const barBg = item.technique === "baseline" ? "#64748b" : (item.is_best ? "#22c55e" : color);

            html += `
                <div style="font-size: 0.8rem;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.2rem;">
                        <span ${isBest}>${item[labelKey]}</span>
                        <span style="font-family: monospace;">${val.toLocaleString()} ${unit}</span>
                    </div>
                    <div style="background: #1e293b; height: 10px; border-radius: 5px; overflow: hidden;">
                        <div style="background: ${barBg}; width: ${pct}%; height: 100%; transition: width 0.3s ease;"></div>
                    </div>
                </div>
            `;
        });
        html += `</div>`;
        container.innerHTML = html;
    },

    renderSizeChart(containerId, data) {
        const container = document.getElementById(containerId);
        if (!container) return;
        if (!data || data.length === 0) {
            container.innerHTML = '<div class="empty-state">No payload size data to chart yet.</div>';
            return;
        }

        let maxVal = Math.max(...data.map(d => Math.max(d.original_size || 0, d.encoded_size || 0)), 1);

        let html = `<div style="display: flex; flex-direction: column; gap: 0.6rem; width: 100%;">`;
        data.forEach(item => {
            const orig = item.original_size || 0;
            const enc = item.encoded_size || 0;
            const origPct = Math.max(2, (orig / maxVal) * 100);
            const encPct = Math.max(2, (enc / maxVal) * 100);
            const ratio = item.compression_ratio ? `${item.compression_ratio.toFixed(2)}x` : '--';

            html += `
                <div style="font-size: 0.8rem;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.2rem;">
                        <span>${item.technique}</span>
                        <span style="font-family: monospace; color: #a5b4fc;">${(enc / 1024).toFixed(1)} KB (Ratio: ${ratio})</span>
                    </div>
                    <div style="display: flex; gap: 4px; height: 10px;">
                        <div style="background: #475569; width: ${origPct}%; height: 100%; border-radius: 4px;" title="Original"></div>
                        <div style="background: #6366f1; width: ${encPct}%; height: 100%; border-radius: 4px;" title="Encoded"></div>
                    </div>
                </div>
            `;
        });
        html += `
            <div style="display: flex; gap: 1rem; font-size: 0.75rem; color: #94a3b8; margin-top: 0.5rem;">
                <span><span style="display:inline-block; width:10px; height:10px; background:#475569; border-radius:2px; margin-right:4px;"></span>Original</span>
                <span><span style="display:inline-block; width:10px; height:10px; background:#6366f1; border-radius:2px; margin-right:4px;"></span>Encoded</span>
            </div>
        </div>`;
        container.innerHTML = html;
    }
};
