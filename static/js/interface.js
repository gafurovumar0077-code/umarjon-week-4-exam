(() => {
    'use strict';

    const root = document.documentElement;
    const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
    const mobile = matchMedia('(max-width: 900px)');
    const svgNamespace = 'http://www.w3.org/2000/svg';

    function element(tag, className, text) {
        const node = document.createElement(tag);
        if (className) node.className = className;
        if (text != null) node.textContent = text;
        return node;
    }

    function icon(name) {
        const svg = document.createElementNS(svgNamespace, 'svg');
        svg.setAttribute('class', 'icon');
        svg.setAttribute('viewBox', '0 0 24 24');
        svg.setAttribute('aria-hidden', 'true');
        const use = document.createElementNS(svgNamespace, 'use');
        use.setAttribute('href', '#icon-' + name);
        svg.append(use);
        return svg;
    }

    function storedSidebar() {
        try { return localStorage.getItem('velora-sidebar') === 'compact'; } catch { return false; }
    }

    function setupSidebar() {
        const sidebar = document.querySelector('#sidebar');
        const toggle = document.querySelector('[data-toggle-sidebar]');
        if (!sidebar || !toggle) return;
        const close = sidebar.querySelector('[data-close-sidebar]');
        const shade = document.querySelector('.drawer-shade');
        const main = document.querySelector('.app-main');
        const active = Array.from(sidebar.querySelectorAll('[data-section-link]'))
            .find(link => link.dataset.sectionLink === document.body.dataset.section);
        if (active) {
            active.classList.add('is-active');
            active.setAttribute('aria-current', location.pathname === new URL(active.href).pathname ? 'page' : 'location');
        }
        const crumbs = document.querySelector('.top-section');
        if (crumbs && active && active.dataset.sectionLink !== 'dashboard') {
            crumbs.textContent = active.getAttribute('aria-label');
        }

        let compact = storedSidebar();
        let open = false;
        function sync() {
            root.dataset.sidebar = !mobile.matches && compact ? 'compact' : 'full';
            root.toggleAttribute('data-drawer-open', open);
            sidebar.inert = mobile.matches && !open;
            main.inert = open;
            close.hidden = !mobile.matches;
            toggle.hidden = false;
            toggle.setAttribute('aria-expanded', String(mobile.matches ? open : !compact));
            const label = mobile.matches ? 'Открыть меню' : (compact ? 'Развернуть меню' : 'Свернуть меню');
            toggle.setAttribute('aria-label', label);
            toggle.title = label;
        }
        function setOpen(value) {
            open = value;
            sync();
            (open ? close : toggle).focus();
        }
        root.dataset.interfaceReady = '';
        sync();
        toggle.addEventListener('click', () => {
            if (mobile.matches) {
                setOpen(true);
            } else {
                compact = !compact;
                try { localStorage.setItem('velora-sidebar', compact ? 'compact' : 'full'); } catch { /* Optional setting. */ }
                sync();
            }
        });
        close.addEventListener('click', () => setOpen(false));
        shade.addEventListener('click', () => setOpen(false));
        mobile.addEventListener('change', () => {
            const focusWasInside = sidebar.contains(document.activeElement);
            open = false;
            sync();
            if (mobile.matches && focusWasInside) toggle.focus();
        });
        document.addEventListener('keydown', event => {
            if (!open) return;
            if (event.key === 'Escape') {
                event.preventDefault();
                setOpen(false);
            } else if (event.key === 'Tab') {
                const controls = Array.from(sidebar.querySelectorAll('a[href], button:not([hidden])'));
                const first = controls[0];
                const last = controls.at(-1);
                if (event.shiftKey && document.activeElement === first) {
                    event.preventDefault();
                    last.focus();
                } else if (!event.shiftKey && document.activeElement === last) {
                    event.preventDefault();
                    first.focus();
                }
            }
        });
    }

    function animatedClose(dialog) {
        if (!dialog.open || dialog.classList.contains('is-closing')) return;
        if (reducedMotion.matches) {
            dialog.close();
            return;
        }
        dialog.classList.add('is-closing');
        setTimeout(() => {
            dialog.classList.remove('is-closing');
            if (dialog.open) dialog.close();
        }, 150);
    }

    function setupDialog(dialog) {
        dialog.querySelector('[data-close-dialog]').addEventListener('click', () => animatedClose(dialog));
        dialog.addEventListener('cancel', event => {
            event.preventDefault();
            animatedClose(dialog);
        });
        dialog.addEventListener('click', event => {
            if (event.target !== dialog) return;
            const bounds = dialog.getBoundingClientRect();
            if (event.clientX < bounds.left || event.clientX > bounds.right
                || event.clientY < bounds.top || event.clientY > bounds.bottom) animatedClose(dialog);
        });
    }

    function setupCommand() {
        const dialog = document.querySelector('[data-command-dialog]');
        const trigger = document.querySelector('[data-open-command]');
        if (!dialog || !trigger || typeof dialog.showModal !== 'function') return;
        const input = dialog.querySelector('input');
        const list = dialog.querySelector('.command-results');
        const empty = dialog.querySelector('.command-empty');
        const links = Array.from(document.querySelectorAll('.sidebar .side-link'));
        if (!links.length) return;
        const normalize = value => value.toLocaleLowerCase('ru').replaceAll('ё', 'е').trim();
        function update() {
            const query = normalize(input.value);
            const fragment = document.createDocumentFragment();
            for (const link of links) {
                const label = link.getAttribute('aria-label');
                if (!normalize(label).includes(query)) continue;
                const item = element('li');
                const result = element('a', '', label);
                result.href = link.href;
                const symbol = link.querySelector('.icon');
                if (symbol) result.prepend(symbol.cloneNode(true));
                item.append(result);
                fragment.append(item);
            }
            empty.hidden = Boolean(fragment.childElementCount);
            list.replaceChildren(fragment);
        }
        const open = () => {
            if (dialog.open || root.hasAttribute('data-drawer-open') || document.querySelector('dialog[open]')) return;
            input.value = '';
            update();
            dialog.showModal();
        };
        trigger.hidden = false;
        if (/Mac|iPhone|iPad/.test(navigator.platform)) trigger.querySelector('kbd').textContent = '⌘ K';
        trigger.addEventListener('click', open);
        input.addEventListener('input', update);
        input.addEventListener('keydown', event => {
            const first = list.querySelector('a');
            if (!first) return;
            if (event.key === 'ArrowDown') {
                event.preventDefault();
                first.focus();
            } else if (event.key === 'Enter' && list.childElementCount === 1) {
                event.preventDefault();
                first.click();
            }
        });
        list.addEventListener('keydown', event => {
            if (!['ArrowUp', 'ArrowDown'].includes(event.key)) return;
            const row = event.target.closest('li');
            if (!row) return;
            event.preventDefault();
            const neighbor = event.key === 'ArrowDown' ? row.nextElementSibling : row.previousElementSibling;
            (neighbor?.querySelector('a') || input).focus();
        });
        document.addEventListener('keydown', event => {
            if (!(event.ctrlKey || event.metaKey) || event.key.toLowerCase() !== 'k') return;
            if (root.hasAttribute('data-drawer-open') || document.querySelector('dialog[open]')) return;
            event.preventDefault();
            open();
        });
        setupDialog(dialog);
    }

    function setupAccount() {
        const account = document.querySelector('.account-menu');
        if (!account) return;
        document.addEventListener('click', event => {
            if (account.open && !account.contains(event.target)) account.open = false;
        });
        account.addEventListener('keydown', event => {
            if (event.key === 'Escape' && account.open) {
                account.open = false;
                account.querySelector('summary').focus();
            }
        });
    }

    function setupPhotos() {
        if (typeof HTMLDialogElement === 'undefined' || typeof HTMLDialogElement.prototype.showModal !== 'function') return;
        const photos = document.querySelectorAll('img.catalog-photo, img.product-photo, img.thumb');
        let dialog;
        function open(photo) {
            if (!dialog) {
                dialog = element('dialog', 'app-dialog photo-dialog');
                dialog.setAttribute('aria-labelledby', 'photo-title');
                const heading = element('div', 'dialog-heading');
                const title = element('h2');
                title.id = 'photo-title';
                const close = element('button', 'icon-button', '×');
                close.type = 'button';
                close.dataset.closeDialog = '';
                close.setAttribute('aria-label', 'Закрыть фото');
                heading.append(title, close);
                dialog.append(heading, element('img'));
                document.body.append(dialog);
                setupDialog(dialog);
            }
            if (dialog.open) return;
            const label = photo.alt || photo.closest('tr')?.querySelector('strong')?.textContent || 'Фотография';
            dialog.querySelector('h2').textContent = label;
            const expanded = dialog.querySelector('img');
            expanded.src = photo.currentSrc || photo.src;
            expanded.alt = label;
            dialog.showModal();
        }
        for (const photo of photos) {
            if (photo.closest('a, button')) continue;
            const button = element('button', 'image-button');
            button.type = 'button';
            button.setAttribute('aria-label', photo.alt ? 'Увеличить фото: ' + photo.alt : 'Увеличить фото');
            photo.before(button);
            button.append(photo);
            button.addEventListener('click', () => open(photo));
        }
    }

    function setupForms() {
        const purchase = document.getElementById('id_purchase');
        const payment = purchase?.form?.elements.paid;
        if (purchase && payment) {
            const updatePaymentLimit = () => {
                const debt = purchase.selectedOptions[0]?.dataset.debt;
                if (debt) payment.max = debt;
                else payment.removeAttribute('max');
            };
            purchase.addEventListener('change', () => {
                updatePaymentLimit();
                payment.value = '';
            });
            updatePaymentLimit();
        }

        document.querySelectorAll('input[type="file"][accept*="image"]').forEach(input => {
            const preview = element('img');
            preview.dataset.uploadPreview = '';
            preview.alt = 'Выбранная фотография';
            preview.hidden = true;
            input.after(preview);
            let url;
            input.addEventListener('change', () => {
                if (url) URL.revokeObjectURL(url);
                const file = input.files[0];
                preview.hidden = !file?.type.startsWith('image/');
                if (preview.hidden) {
                    preview.removeAttribute('src');
                    url = undefined;
                } else {
                    url = URL.createObjectURL(file);
                    preview.src = url;
                }
            });
        });

        document.querySelectorAll('.date-filter').forEach(form => {
            const start = form.elements.start;
            const end = form.elements.end;
            if (!start || !end) return;
            const validate = () => {
                end.setCustomValidity(start.value && end.value && end.value < start.value ? 'Конец периода должен быть не раньше его начала.' : '');
            };
            form.addEventListener('input', validate);
            validate();
        });

        document.querySelectorAll('.auth-content input[type="password"]').forEach(input => {
            const button = element('button', 'password-toggle', 'Показать');
            button.type = 'button';
            button.setAttribute('aria-controls', input.id);
            button.addEventListener('click', () => {
                const revealed = input.type === 'password';
                input.type = revealed ? 'text' : 'password';
                button.textContent = revealed ? 'Скрыть' : 'Показать';
                button.setAttribute('aria-pressed', String(revealed));
            });
            button.setAttribute('aria-pressed', 'false');
            const wrapper = element('div', 'password-field');
            input.before(wrapper);
            wrapper.append(input, button);
        });

        const busy = new Set();
        document.addEventListener('submit', event => {
            const button = event.submitter;
            if (event.defaultPrevented || !button || !button.classList.contains('button')) return;
            button.dataset.submitBusy = '';
            button.setAttribute('aria-busy', 'true');
            busy.add(button);
        });
        window.addEventListener('pageshow', () => {
            for (const button of busy) {
                delete button.dataset.submitBusy;
                button.removeAttribute('aria-busy');
            }
            busy.clear();
        });

        document.addEventListener('invalid', event => {
            const input = event.target;
            input.setAttribute('aria-invalid', 'true');
        }, true);
        document.addEventListener('input', event => event.target.removeAttribute('aria-invalid'));
    }

    function setupNotifications() {
        const stack = document.querySelector('.toast-stack');
        if (!stack) return;
        document.querySelectorAll('[data-notification]').forEach(message => {
            const kind = message.dataset.kind;
            const toast = element('div', 'toast');
            toast.dataset.kind = kind;
            const close = element('button', 'icon-button', '×');
            close.type = 'button';
            close.setAttribute('aria-label', 'Закрыть уведомление');
            close.addEventListener('click', () => {
                toast.remove();
                document.querySelector('main')?.focus({ preventScroll: true });
            });
            toast.append(icon(kind === 'success' ? 'check' : 'alert'), element('p', '', message.textContent.trim()), close);
            // Keep form and status feedback in its original location.
            if (message.closest('.messages')) message.hidden = true;
            stack.append(toast);
        });
    }

    function setupTables() {
        const collator = new Intl.Collator('ru', { numeric: true, sensitivity: 'base' });
        const sortValue = cell => {
            const raw = cell.dataset.sortValue || cell.textContent.trim();
            const date = raw.match(/^(\d{2})\.(\d{2})\.(\d{4})(?:\s+(\d{2}):(\d{2}))?$/);
            if (date) return Number(date[3] + date[2] + date[1] + (date[4] || '00') + (date[5] || '00'));
            const number = raw.replace(/\s/g, '').replace(/(?:сомони|с\.)$/u, '').replace(',', '.');
            return /^[-−+]?\d+(?:\.\d+)?$/.test(number) ? Number(number.replace('−', '-')) : raw;
        };
        document.querySelectorAll('.table-wrap > table').forEach(table => {
            const wrapper = table.parentElement;
            const body = table.tBodies[0];
            const headings = table.tHead?.rows[0]?.cells;
            if (!body || !headings?.length) return;
            const rows = Array.from(body.rows);
            const empty = rows.find(row => row.cells.length === 1 && row.cells[0].colSpan > 1);
            if (empty) empty.cells[0].colSpan = headings.length;
            wrapper.tabIndex = 0;
            wrapper.setAttribute('role', 'region');
            wrapper.setAttribute('aria-label', 'Таблица с прокруткой');
            if (rows.length < 2 || rows.some(row => row.cells.length !== headings.length)) return;
            let noMatch = null;
            Array.from(headings).forEach((heading, column) => {
                const title = heading.textContent.trim();
                if (!title || /действи|приёмка/i.test(title) || heading.querySelector('a, button')) return;
                const button = element('button', 'table-sort', title);
                button.type = 'button';
                button.title = 'Сортировать по столбцу';
                heading.replaceChildren(button);
                button.addEventListener('click', () => {
                    const ascending = heading.getAttribute('aria-sort') !== 'ascending';
                    Array.from(headings).forEach(cell => cell.removeAttribute('aria-sort'));
                    heading.setAttribute('aria-sort', ascending ? 'ascending' : 'descending');
                    const sorted = rows.map(row => ({ row, value: sortValue(row.cells[column]) }));
                    sorted.sort((left, right) => {
                        const a = left.value;
                        const b = right.value;
                        const order = typeof a === 'number' && typeof b === 'number' ? a - b : collator.compare(String(a), String(b));
                        return ascending ? order : -order;
                    });
                    const fragment = document.createDocumentFragment();
                    sorted.forEach(({ row }) => fragment.append(row));
                    body.insertBefore(fragment, noMatch);
                });
            });
            if (rows.length < 7 || table.closest('[data-no-filter]')) return;
            const toolbar = element('div', 'table-filter');
            const query = element('input');
            query.type = 'search';
            query.placeholder = 'Фильтр по строкам';
            query.setAttribute('aria-label', 'Фильтр по строкам таблицы');
            const count = element('output', '', String(rows.length) + ' записей');
            noMatch = body.insertRow();
            const message = noMatch.insertCell();
            message.colSpan = headings.length;
            message.className = 'empty';
            message.textContent = 'По этому запросу ничего не найдено.';
            noMatch.hidden = true;
            const index = rows.map(row => row.textContent.toLocaleLowerCase('ru'));
            query.addEventListener('input', () => {
                const filter = query.value.toLocaleLowerCase('ru').trim();
                let visible = 0;
                rows.forEach((row, position) => {
                    const match = index[position].includes(filter);
                    row.hidden = !match;
                    if (match) visible += 1;
                });
                noMatch.hidden = Boolean(visible);
                count.textContent = String(visible) + ' из ' + rows.length;
            });
            toolbar.append(query, count);
            wrapper.before(toolbar);
        });
    }

    function setupMotion() {
        if (reducedMotion.matches) return;
        root.dataset.motionReady = '';
        const groups = document.querySelectorAll('.stats-grid, .analytics-grid, .workspace-grid, .summary-grid, .catalog-grid, .landing-features, .module-grid, .reference-catalog .grid');
        groups.forEach(group => {
            Array.from(group.children).slice(0, 9).forEach((child, i) => {
                child.dataset.reveal = '';
                child.style.setProperty('--reveal-delay', (i * 32) + 'ms');
            });
        });
        for (const table of document.querySelectorAll('.table-wrap > table')) {
            Array.from(table.tBodies[0]?.rows || []).slice(0, 6).forEach((row, index) => {
                row.dataset.reveal = '';
                row.style.setProperty('--reveal-delay', index * 23 + 'ms');
            });
        }
        for (const value of document.querySelectorAll('.stat-value[data-count-value]')) {
            const amount = Number(value.dataset.countValue);
            if (!amount || !Number.isFinite(amount)) continue;
            const final = value.textContent.trim();
            const digits = value.dataset.countValue.split('.')[1]?.length || 0;
            const format = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: digits, minimumFractionDigits: digits });
            const suffix = value.dataset.unit ? ' ' + value.dataset.unit : '';
            const original = element('span', 'sr-only', final);
            const display = element('span', '', final);
            display.setAttribute('aria-hidden', 'true');
            value.replaceChildren(original, display);
            const start = performance.now();
            const tick = time => {
                const fraction = Math.min(1, (time - start) / 530);
                if (fraction >= 1 || reducedMotion.matches) {
                    display.textContent = final;
                    return;
                }
                display.textContent = format.format(amount * (1 - Math.pow(1 - fraction, 3))) + suffix;
                requestAnimationFrame(tick);
            };
            requestAnimationFrame(tick);
        }

        if (!matchMedia('(hover: hover) and (pointer: fine)').matches) return;
        const halo = element('div', 'cursor-halo');
        halo.setAttribute('aria-hidden', 'true');
        document.body.prepend(halo);
        let frame = 0;
        let lastMagnetic;
        document.addEventListener('pointermove', event => {
            if (reducedMotion.matches || event.pointerType !== 'mouse' || frame) return;
            const target = event.target;
            const x = event.clientX;
            const y = event.clientY;
            frame = requestAnimationFrame(() => {
                frame = 0;
                if (root.dataset.theme === 'dark') {
                    halo.style.transform = 'translate3d(' + (x - 140) + 'px,' + (y - 140) + 'px,0)';
                    halo.classList.add('is-visible');
                }
                const spot = target.closest('[data-spotlight]');
                if (spot) {
                    const rect = spot.getBoundingClientRect();
                    spot.style.setProperty('--spot-x', (x - rect.left) + 'px');
                    spot.style.setProperty('--spot-y', (y - rect.top) + 'px');
                }
                const magnet = target.closest('[data-magnetic]');
                if (lastMagnetic && lastMagnetic !== magnet) lastMagnetic.style.removeProperty('translate');
                if (magnet) {
                    const rect = magnet.getBoundingClientRect();
                    const dx = Math.max(-4, Math.min(4, (x - rect.left - rect.width / 2) * .055));
                    const dy = Math.max(-3, Math.min(3, (y - rect.top - rect.height / 2) * .13));
                    magnet.style.translate = dx + 'px ' + dy + 'px';
                }
                lastMagnetic = magnet;
            });
        }, { passive: true });
        document.documentElement.addEventListener('pointerleave', () => {
            halo.classList.remove('is-visible');
            lastMagnetic?.style.removeProperty('translate');
        });
    }

    setupSidebar();
    setupCommand();
    setupAccount();
    setupPhotos();
    setupForms();
    setupTables();
    setupNotifications();
    setupMotion();
})();
