(() => {
    'use strict';

    const monthShort = new Intl.DateTimeFormat('ru-RU', { month: 'short', timeZone: 'UTC' });
    const monthLong = new Intl.DateTimeFormat('ru-RU', { month: 'long', year: 'numeric', timeZone: 'UTC' });
    const number = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 0 });
    const money = new Intl.NumberFormat('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

    function node(tag, className, text) {
        const element = document.createElement(tag);
        if (className) element.className = className;
        if (text != null) element.textContent = text;
        return element;
    }

    function monthKey(date) {
        return date.toISOString().slice(0, 7);
    }

    function pointValues(sources, moneyChart) {
        const months = new Map();
        for (const point of sources) {
            const { month, price } = point.dataset;
            if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(month)) continue;
            const group = months.get(month) || { records: 0, value: 0 };
            group.records += 1;
            group.value += moneyChart ? Math.round(Number(price) * 100) || 0 : 1;
            months.set(month, group);
        }
        return months;
    }

    function lineGraphic(points, left, span) {
        const namespace = 'http://www.w3.org/2000/svg';
        const svg = document.createElementNS(namespace, 'svg');
        svg.setAttribute('class', 'plot-line');
        svg.setAttribute('viewBox', '0 0 100 100');
        svg.setAttribute('preserveAspectRatio', 'none');
        svg.setAttribute('aria-hidden', 'true');
        const coordinates = points.map(({ value }, index) => {
            const x = (index + .5) / points.length * 100;
            const y = 95 - (value - left) / span * 90;
            return x + ',' + y;
        });
        const line = document.createElementNS(namespace, 'path');
        line.setAttribute('d', 'M' + coordinates.join(' L'));
        line.setAttribute('pathLength', '1');
        const fill = document.createElementNS(namespace, 'path');
        const baseline = 95 - (0 - left) / span * 90;
        fill.setAttribute('class', 'plot-fill');
        fill.setAttribute('d', 'M' + coordinates.join(' L') + ' L' + coordinates.at(-1).split(',')[0] + ',' + baseline
            + ' L' + coordinates[0].split(',')[0] + ',' + baseline + 'Z');
        svg.append(fill, line);
        return svg;
    }

    function chartTable(points, renderValue) {
        const details = node('details', 'chart-data');
        const wrapper = node('div', 'table-wrap disclosure-body');
        const table = node('table');
        const header = table.createTHead().insertRow();
        for (const label of ['Месяц', 'Значение']) {
            const heading = node('th', '', label);
            heading.scope = 'col';
            header.append(heading);
        }
        const body = table.createTBody();
        for (const point of points) {
            const row = body.insertRow();
            row.append(node('td', '', monthLong.format(point.date)), node('td', 'numeric', renderValue(point.value)));
        }
        wrapper.append(table);
        details.append(node('summary', '', 'Таблица данных'), wrapper);
        return details;
    }

    function renderMonthlyChart(card, source) {
        const moneyChart = card.dataset.monthlyChart === 'money';
        const format = value => moneyChart ? money.format(value / 100) + ' с.' : number.format(value);
        const months = pointValues(source, moneyChart);
        if (!months.size) return;
        const view = card.querySelector('[data-chart-view]');
        const plot = view.querySelector('[data-chart-plot]');
        const total = view.querySelector('[data-chart-total]');
        const empty = view.querySelector('[data-chart-empty]');
        const select = view.querySelector('select');
        const latestMonth = [...months.keys()].sort().at(-1);
        const month = latestMonth > view.dataset.currentMonth ? latestMonth : view.dataset.currentMonth;
        const end = new Date(month + '-01T00:00:00Z');

        function draw() {
            const length = Number(select.value);
            const points = Array.from({ length }, (_, index) => {
                const date = new Date(end.getTime());
                date.setUTCMonth(end.getUTCMonth() - length + 1 + index);
                const info = months.get(monthKey(date));
                return { date, value: info?.value || 0, records: info?.records || 0 };
            });
            const hasRecords = points.some(point => point.records > 0);
            empty.hidden = hasRecords;
            plot.hidden = !hasRecords;
            total.textContent = hasRecords ? 'Итого: ' + format(points.reduce((sum, point) => sum + point.value, 0)) : '';
            if (!hasRecords) {
                plot.replaceChildren();
                return;
            }

            const area = node('div', 'plot-area');
            const buttons = node('div', 'plot-points');
            const labels = node('div', 'plot-labels');
            const tooltip = node('div', 'plot-tooltip', 'Выберите месяц, чтобы увидеть значение.');
            labels.setAttribute('aria-hidden', 'true');
            buttons.style.setProperty('--points', points.length);
            labels.style.setProperty('--points', points.length);
            if (points.length > 6) labels.dataset.dense = '';
            const low = Math.min(0, ...points.map(point => point.value));
            const high = Math.max(0, ...points.map(point => point.value));
            const span = high - low || 1;
            points.forEach((point, index) => {
                const info = monthLong.format(point.date) + ' · ' + format(point.value);
                const pointButton = node('button', 'plot-point');
                pointButton.type = 'button';
                pointButton.setAttribute('aria-label', info);
                pointButton.setAttribute('aria-pressed', 'false');
                pointButton.title = info;
                if (!moneyChart) {
                    const bar = node('span', 'plot-bar');
                    bar.style.setProperty('--bar-height', Math.max(0, point.value / span * 88) + '%');
                    bar.style.setProperty('--reveal-delay', Math.min(index, 8) * 25 + 'ms');
                    pointButton.append(bar);
                }
                pointButton.addEventListener('focus', () => { tooltip.textContent = info; });
                pointButton.addEventListener('pointerenter', () => { tooltip.textContent = info; });
                pointButton.addEventListener('click', () => {
                    const previous = buttons.querySelector('.is-selected');
                    if (previous) {
                        previous.classList.remove('is-selected');
                        previous.setAttribute('aria-pressed', 'false');
                    }
                    pointButton.classList.add('is-selected');
                    pointButton.setAttribute('aria-pressed', 'true');
                    tooltip.textContent = info;
                });
                buttons.append(pointButton);
                labels.append(node('span', '', monthShort.format(point.date).replace('.', '')));
            });
            area.append(buttons);
            if (moneyChart) area.append(lineGraphic(points, low, span));
            plot.replaceChildren(area, labels, tooltip, chartTable(points, format));
        }
        select.addEventListener('change', draw);
        draw();
        view.hidden = false;
    }

    function renderStatus(source) {
        const panel = document.querySelector('[data-production-status]');
        if (!panel) return;
        const visual = panel.querySelector('[data-status-visual]');
        if (!source.length) {
            panel.querySelector('.chart-head').after(node('p', 'chart-empty', 'Комплекты пока не создавались.'));
            return;
        }
        const counts = { work: 0, packed: 0, received: 0, sold: 0 };
        for (const point of source) counts[point.dataset.stage] += 1;
        const colors = ['--gold', '--series-blue', '--series-green', '--series-grey'];
        const segments = [];
        let offset = 0;
        visual.querySelectorAll('[data-status]').forEach((row, index) => {
            const value = counts[row.dataset.status];
            const end = offset + value / source.length * 100;
            if (value) segments.push('var(' + colors[index] + ') ' + offset + '% ' + end + '%');
            offset = end;
            row.querySelector('strong').textContent = number.format(value);
        });
        const ring = panel.querySelector('.status-ring');
        ring.setAttribute('aria-hidden', 'true');
        ring.style.setProperty('--ring', 'conic-gradient(' + segments.join(',') + ')');
        ring.querySelector('[data-status-total]').textContent = number.format(source.length);
        visual.hidden = false;
    }

    function comparisonRow(label, value, amount, max, tone = '') {
        const row = node('div', amount < 0 ? 'negative' : '');
        const term = node('dt', '', label);
        const data = node('dd');
        const track = node('span', 'progress-track ' + tone);
        const bar = node('span');
        track.setAttribute('aria-hidden', 'true');
        bar.style.setProperty('--progress', (max > 0 ? Math.abs(amount) / max * 100 : 0) + '%');
        track.append(bar);
        term.append(node('strong', '', value));
        data.append(track);
        row.append(term, data);
        return row;
    }

    function populateComparison(list, values) {
        const maximum = Math.max(0, ...values.map(item => Math.abs(item.amount)));
        list.replaceChildren(...values.map(({ label, amount, value, tone }) => comparisonRow(label, value, amount, maximum, tone)));
        list.hidden = false;
    }

    function renderPayments(source) {
        const panel = document.querySelector('[data-sales-payments]');
        if (!panel) return;
        if (!source.length) {
            panel.querySelector('.chart-head').after(node('p', 'chart-empty', 'Зарегистрированных продаж пока нет.'));
            return;
        }
        let paid = 0;
        let price = 0;
        for (const point of source) {
            price += Math.round(Number(point.dataset.price) * 1000);
            paid += Math.round(Number(point.dataset.paid) * 1000);
        }
        const debt = price - paid;
        const amount = value => money.format(value / 1000) + ' с.';
        populateComparison(panel.querySelector('[data-payment-values]'), [
            { label: 'Сумма сделок', amount: price, value: amount(price), tone: 'tone-work' },
            { label: 'Оплачено', amount: paid, value: amount(paid), tone: 'tone-received' },
            { label: 'Остаток оплаты', amount: debt, value: amount(debt), tone: 'tone-packed' }
        ]);
    }

    function renderMaterialAlert() {
        const panel = document.querySelector('[data-material-alert]');
        if (!panel) return;
        const shortage = Array.from(panel.querySelector('template').content.querySelectorAll('a'));
        if (!shortage.length) return;
        panel.querySelector('[data-material-count]').textContent = 'Позиций с нулевым или отрицательным остатком: ' + shortage.length;
        const list = panel.querySelector('[data-material-list]');
        shortage.slice(0, 5).forEach(link => {
            const item = node('li');
            item.append(link.cloneNode(true), node('span', 'badge badge-warning', 'Нет остатка'));
            list.append(item);
        });
        panel.hidden = false;
    }

    function financialRows(scope, kind) {
        const rows = Array.from(scope.querySelectorAll('[data-metric]')).map(metric => {
            const amount = metric.dataset.amount ? Number(metric.dataset.amount) : NaN;
            return {
                label: metric.dataset.label, amount,
                value: money.format(amount) + ' с.',
                tone: metric.dataset.tone || ''
            };
        });
        const expected = kind === 'trade' ? 4 : 3;
        if (rows.length !== expected || rows.some(row => !Number.isFinite(row.amount))) throw new Error('Report values unavailable');
        return rows;
    }

    function inventory(scope) {
        const table = scope.querySelector('[data-stock-table]');
        if (!table) throw new Error('Inventory unavailable');
        const rows = table.querySelectorAll('tr[data-available][data-shortage]');
        return Array.from(rows, row => {
            const count = row.dataset.available ? Number(row.dataset.available) : NaN;
            const missing = row.dataset.shortage ? Number(row.dataset.shortage) : NaN;
            if (!Number.isFinite(count) || !Number.isFinite(missing)) throw new Error('Inventory values unavailable');
            return { label: row.cells[0].textContent.trim(), count, missing };
        });
    }

    function stockRows(scope) {
        const stock = inventory(scope);
        const available = stock.reduce((sum, row) => sum + row.count, 0);
        const shortage = stock.filter(row => row.missing > 0).length;
        return [
            { label: 'Комплектов на складе', value: number.format(available) },
            { label: 'Моделей ниже минимума', value: number.format(shortage) }
        ];
    }

    function setupReportPreviews() {
        document.querySelectorAll('[data-summary-url]').forEach(card => {
            const button = card.querySelector('[data-load-summary]');
            const results = card.querySelector('[data-summary-results]');
            const skeleton = card.querySelector('.summary-skeleton');
            const status = card.querySelector('.summary-status');
            button.hidden = false;
            button.addEventListener('click', async () => {
                const controller = new AbortController();
                const timeout = setTimeout(() => controller.abort(), 12000);
                const kind = card.dataset.summaryKind;
                button.disabled = true;
                button.textContent = 'Загрузка…';
                results.hidden = true;
                skeleton.hidden = false;
                status.textContent = '';
                status.hidden = true;
                card.setAttribute('aria-busy', 'true');
                try {
                    const response = await fetch(card.dataset.summaryUrl, {
                        mode: 'same-origin', credentials: 'same-origin', redirect: 'error', cache: 'no-store', signal: controller.signal
                    });
                    if (!response.ok) throw new Error('Report unavailable');
                    const documentFragment = document.createElement('template');
                    documentFragment.innerHTML = await response.text();
                    const scope = documentFragment.content.querySelector('main#main-content');
                    if (!scope || (kind !== 'stock' && scope.querySelector('[data-report-kind]')?.dataset.reportKind !== kind)) {
                        throw new Error('Unexpected page');
                    }
                    const rows = kind === 'stock' ? stockRows(scope) : financialRows(scope, kind);
                    results.replaceChildren(...rows.map(({ label, value }) => {
                        const row = node('div');
                        row.append(node('dt', '', label), node('dd', '', value));
                        return row;
                    }));
                    results.hidden = false;
                    button.textContent = 'Обновить итоги';
                    status.textContent = 'Итоги загружены.';
                    status.classList.add('sr-only');
                } catch {
                    status.classList.remove('sr-only');
                    status.textContent = 'Не удалось загрузить итоги. Повторите попытку или откройте раздел.';
                    button.textContent = 'Повторить';
                } finally {
                    clearTimeout(timeout);
                    status.hidden = false;
                    skeleton.hidden = true;
                    button.disabled = false;
                    card.removeAttribute('aria-busy');
                }
            });
        });
    }

    const report = document.querySelector('[data-report-kind]');
    if (report) {
        try {
            const values = financialRows(report, report.dataset.reportKind);
            populateComparison(report.querySelector('[data-report-chart]'), values);
            report.querySelector('[data-report-chart-panel]').hidden = false;
        } catch { /* Keep the server-rendered totals available even when chart values are missing. */ }
    }
    const stockChart = document.querySelector('[data-stock-chart]');
    if (stockChart) {
        try {
            const values = inventory(document).filter(row => row.missing > 0)
                .sort((left, right) => right.missing - left.missing).slice(0, 5)
                .map(row => ({ label: row.label, value: number.format(row.missing) + ' компл.', amount: row.missing }));
            if (values.length) {
                populateComparison(stockChart.querySelector('.comparison'), values);
                stockChart.hidden = false;
            }
        } catch { /* The warehouse table remains available. */ }
    }
    document.querySelectorAll('[data-monthly-chart]').forEach(card => {
        const sources = Array.from(card.querySelector('[data-chart-source]').content.children);
        renderMonthlyChart(card, sources);
        if (card.dataset.monthlyChart === 'units') renderStatus(sources);
        else renderPayments(sources);
    });
    renderMaterialAlert();
    setupReportPreviews();
})();
