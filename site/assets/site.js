/* Local-only search and responsive navigation; no tracking, network or framework. */
(() => {
  const menu = document.querySelector('[data-menu-toggle]');
  const nav = document.getElementById('site-nav');
  if (menu && nav) {
    const close = () => {
      menu.setAttribute('aria-expanded', 'false');
      nav.classList.remove('is-open');
    };
    menu.addEventListener('click', () => {
      const open = menu.getAttribute('aria-expanded') !== 'true';
      menu.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
    });
    nav.addEventListener('click', event => {
      if (event.target.closest('a')) close();
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && nav.classList.contains('is-open')) {
        close();
        menu.focus();
      }
    });
  }

  // Only one index page is attached to the DOM at a time. The full catalogue
  // is a small JSON manifest; thumbnails for other pages are never created.
  const input = document.querySelector('[data-search-input]');
  const grid = document.querySelector('[data-post-grid]');
  if (!input || !grid) return;

  const select = document.querySelector('[data-category-filter]');
  const facetSelects = [...document.querySelectorAll('[data-facet-filter]')];
  const resetFilters = document.querySelector('[data-filter-reset]');
  const visibleCount = document.querySelector('[data-visible-count]');
  const empty = document.querySelector('[data-no-results]');
  const pager = document.querySelector('[data-home-pagination]');
  const pageSize = Math.max(1, Number(grid.dataset.pageSize) || 8);
  const initialMarkup = grid.innerHTML;
  const normalized = value => String(value || '').normalize('NFKC').trim().toLocaleLowerCase();
  const args = new URLSearchParams(location.search);
  input.value = args.get('q') || '';
  if (select && [...select.options].some(option => option.value === args.get('category'))) {
    select.value = args.get('category');
  }
  facetSelects.forEach(control => {
    const value = args.get(control.dataset.facetFilter) || '';
    control.value = [...control.options].some(option => option.value === value) ? value : '';
  });
  let page = Math.max(1, Number.parseInt(args.get('page'), 10) || 1);
  let catalogue = null;
  let specials = [];
  let pending = null;

  function element(tag, cls, value) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (value !== undefined) node.textContent = String(value);
    return node;
  }

  function link(label, href, cls) {
    const node = element('a', cls, label);
    node.href = href;
    return node;
  }

  function buildCard(post, index) {
    const card = element('article', 'index-card post-card');
    card.setAttribute('data-post-card', '');
    card.dataset.category = post.category;
    card.dataset.search = normalized([
      post.title, post.subtitle, post.summary, post.category, post.category_title,
      post.topic, post.topic_title, post.paper_title, post.question_number, post.facet_terms, ...(post.tags || [])
    ].join(' '));

    card.append(element('span', 'index-order', String(index + 1).padStart(2, '0')));
    const imageLink = link('', post.url, 'index-image-link');
    imageLink.setAttribute('aria-label', '阅读 ' + post.title);
    const image = element('img', 'article-cover-thumb');
    image.src = post.cover_src;
    image.alt = '';
    image.loading = 'lazy';
    image.decoding = 'async';
    imageLink.append(image);
    card.append(imageLink);

    const main = element('div', 'index-main');
    const kicker = element('div', 'index-kicker');
    kicker.append(document.createTextNode(post.category_title + ' '));
    kicker.append(element('span', '', '/'));
    kicker.append(document.createTextNode(' ' + post.topic_title));
    main.append(kicker);
    const heading = element('h3');
    heading.append(link(post.title, post.url));
    main.append(heading, element('p', '', post.subtitle));
    const tags = element('div', 'index-tags');
    tags.append(element('span', '', post.reading_minutes + ' 分钟'));
    tags.append(element('span', '', post.published));
    if (post.paper_title && post.paper_id) {
      tags.append(link('第 ' + post.question_number + ' 题 · ' + post.paper_title,
        'papers/' + post.paper_id + '/', 'paper-source'));
    }
    if (post.paper) {
      const paper = link('题源说明 ↗', post.paper, 'paper-source');
      paper.target = '_blank';
      paper.rel = 'noopener noreferrer';
      paper.setAttribute('aria-label', '题源说明：' + post.title);
      tags.append(paper);
    }
    main.append(tags);
    card.append(main);
    const arrow = link('↗', post.url, 'index-arrow');
    arrow.setAttribute('aria-label', '阅读 ' + post.title);
    card.append(arrow);
    return card;
  }

  function writeLocation(push) {
    if (location.protocol !== 'http:' && location.protocol !== 'https:') return;
    const url = new URL(location.href);
    if (input.value.trim()) url.searchParams.set('q', input.value.trim());
    else url.searchParams.delete('q');
    if (select && select.value) url.searchParams.set('category', select.value);
    else url.searchParams.delete('category');
    facetSelects.forEach(control => {
      const key = control.dataset.facetFilter;
      if (control.value) url.searchParams.set(key, control.value);
      else url.searchParams.delete(key);
    });
    if (page > 1) url.searchParams.set('page', String(page));
    else url.searchParams.delete('page');
    if (url.href !== location.href) history[push ? 'pushState' : 'replaceState']({}, '', url);
  }

  function renderPager(totalPages) {
    if (!pager) return;
    pager.replaceChildren();
    pager.hidden = totalPages <= 1;
    if (totalPages <= 1) return;
    const addButton = (text, target, cls, disabled, current) => {
      const button = element('button', cls, text);
      button.type = 'button';
      button.disabled = disabled;
      if (current) button.setAttribute('aria-current', 'page');
      button.setAttribute('aria-label', current ? '当前第 ' + target + ' 页' : '转到第 ' + target + ' 页');
      button.addEventListener('click', () => {
        page = target;
        render();
        writeLocation(true);
        grid.scrollIntoView({block: 'start'});
        const selected = pager.querySelector('[aria-current="page"]');
        if (selected) selected.focus({preventScroll: true});
      });
      pager.append(button);
    };
    addButton('← 上一页', page - 1, 'page-control', page === 1, false);
    const nums = [...new Set([1, 2, page - 1, page, page + 1, totalPages - 1, totalPages])]
      .filter(n => n > 0 && n <= totalPages).sort((a, b) => a - b);
    let last = 0;
    for (const num of nums) {
      if (last && num > last + 1) pager.append(element('span', 'page-ellipsis', '…'));
      addButton(String(num), num, 'page-number' + (num === page ? ' is-current' : ''), false, num === page);
      last = num;
    }
    addButton('下一页 →', page + 1, 'page-control', page === totalPages, false);
  }

  function renderSpecialMatches() {
    const section = document.querySelector('[data-special-search]');
    const results = document.querySelector('[data-special-results]');
    const count = document.querySelector('[data-special-count]');
    if (!section || !results) return;
    // A small, explicit synonym normalization is safer than fabricating exam tags.
    const searchText = value => normalized(value).replace(/最佳/g, '最优');
    const terms = searchText(input.value).split(/\s+/).filter(Boolean);
    const activeFilters = Boolean(select && select.value) || facetSelects.some(control => Boolean(control.value));
    const matching = terms.length && !activeFilters ? specials.filter(item => {
      const haystack = searchText([item.title, item.description, item.series, item.series_description].join(' '));
      return terms.every(term => haystack.includes(term));
    }).sort((a, b) => {
      const score = item => terms.reduce((sum, term) =>
        sum + (searchText(item.title).includes(term) ? 8 : 0)
            + (searchText(item.description).includes(term) ? 4 : 0)
            + (searchText(item.series).includes(term) ? 2 : 0), 0);
      return score(b) - score(a);
    }) : [];
    const shown = matching.slice(0, 6);
    results.replaceChildren(...shown.map(item => {
      const card = element('article', 'special-match-card');
      const context = element('small', '', item.series);
      const heading = element('h4');
      heading.append(link(item.title, item.url));
      card.append(context, heading, element('p', '', item.description));
      return card;
    }));
    if (count) count.textContent = matching.length + ' 项匹配' + (matching.length > shown.length ? ' · 显示前 6 项' : '');
    section.hidden = shown.length === 0;
  }

  function render() {
    if (!catalogue) return;
    const terms = normalized(input.value).split(/\s+/).filter(Boolean);
    const category = select ? select.value : '';
    const matching = catalogue.filter(post => {
      const text = normalized([
        post.title, post.subtitle, post.summary, post.category, post.category_title,
        post.topic, post.topic_title, post.paper_title, post.question_number, post.facet_terms, ...(post.tags || [])
      ].join(' '));
      const facetMatch = facetSelects.every(control => {
        if (!control.value) return true;
        const dimension = control.dataset.facetFilter;
        if (dimension === 'paper') return post.paper_id === control.value;
        const values = post.facets && post.facets[dimension];
        return Array.isArray(values) && values.includes(control.value);
      });
      return (!category || post.category === category) && facetMatch && terms.every(term => text.includes(term));
    });
    const totalPages = Math.max(1, Math.ceil(matching.length / pageSize));
    page = Math.min(page, totalPages);
    const offset = (page - 1) * pageSize;
    const shown = matching.slice(offset, offset + pageSize);
    grid.replaceChildren(...shown.map((post, i) => buildCard(post, offset + i)));
    if (visibleCount) {
      const first = shown.length ? offset + 1 : 0;
      visibleCount.textContent = '显示 ' + first + '–' + (offset + shown.length) +
        ' / ' + matching.length + ' 篇（全库 ' + catalogue.length + ' 篇）';
    }
    if (empty) empty.hidden = matching.length !== 0;
    renderPager(totalPages);
    renderSpecialMatches();
  }

  function loadIndex() {
    if (!pending) {
      const articleIndex = Array.isArray(window.__XM_INDEX_DATA__)
        ? Promise.resolve(window.__XM_INDEX_DATA__)
        : fetch('posts.json').then(response => {
            if (!response.ok) throw new Error('文章索引加载失败');
            return response.json();
          });
      // The optional specialty index must never disable the primary article catalogue.
      const specialtyIndex = fetch('specials-search.json').then(response => {
        if (!response.ok) throw new Error('专题索引加载失败');
        return response.json();
      }).catch(() => []);
      pending = Promise.all([articleIndex, specialtyIndex])
        .then(([posts, specialEntries]) => {
          if (!Array.isArray(posts)) throw new Error('文章索引格式错误');
          catalogue = posts;
          specials = Array.isArray(specialEntries) ? specialEntries : [];
          render();
        }).catch(() => {
          // Network failures are retryable on a later search interaction.
          pending = null;
          grid.innerHTML = initialMarkup;
          if (visibleCount) visibleCount.textContent = '索引暂不可用，请重试或前往文章归档';
        });
    }
    return pending;
  }

  input.addEventListener('input', () => {
    page = 1;
    if (catalogue) { render(); writeLocation(false); }
    else loadIndex().then(() => writeLocation(false));
  });
  if (select) select.addEventListener('change', () => {
    page = 1;
    if (catalogue) { render(); writeLocation(true); }
    else loadIndex().then(() => writeLocation(true));
  });
  facetSelects.forEach(control => control.addEventListener('change', () => {
    page = 1;
    if (catalogue) { render(); writeLocation(true); }
    else loadIndex().then(() => writeLocation(true));
  }));
  if (resetFilters) resetFilters.addEventListener('click', () => {
    input.value = '';
    if (select) select.value = '';
    facetSelects.forEach(control => { control.value = ''; });
    page = 1;
    if (catalogue) { render(); writeLocation(true); }
    else loadIndex().then(() => writeLocation(true));
    input.focus();
  });
  window.addEventListener('popstate', () => {
    const state = new URLSearchParams(location.search);
    input.value = state.get('q') || '';
    if (select) select.value = state.get('category') || '';
    facetSelects.forEach(control => {
      const value = state.get(control.dataset.facetFilter) || '';
      control.value = [...control.options].some(option => option.value === value) ? value : '';
    });
    page = Math.max(1, Number.parseInt(state.get('page'), 10) || 1);
    render();
  });
  loadIndex();
})();
