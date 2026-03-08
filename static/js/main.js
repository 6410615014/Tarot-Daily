document.addEventListener('DOMContentLoaded', () => {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (window.bootstrap?.Tooltip) {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((node) => {
      new window.bootstrap.Tooltip(node);
    });
  }

  // Smooth image reveal for content-heavy pages.
  document.querySelectorAll('img[loading="lazy"], .reading-card-image, .result-evidence').forEach((img) => {
    img.classList.add('image-fade-in', 'loading-skeleton');
    const onReady = () => {
      img.classList.add('is-loaded');
      img.classList.remove('loading-skeleton');
    };
    if (img.complete && img.naturalWidth > 0) {
      onReady();
    } else {
      img.addEventListener('load', onReady, { once: true });
      img.addEventListener('error', () => {
        img.classList.remove('loading-skeleton');
        img.classList.add('is-loaded');
      }, { once: true });
    }
  });

  let lastScrollY = window.scrollY;
  let scrollDirection = 'down';
  window.addEventListener('scroll', () => {
    const y = window.scrollY;
    scrollDirection = y < lastScrollY ? 'up' : 'down';
    lastScrollY = y;
  }, { passive: true });

  const wowRevealNodes = [...document.querySelectorAll('.card-detail-page .wow-reveal-card.reveal-on-scroll')];
  if (wowRevealNodes.length) {
    wowRevealNodes.forEach((node, idx) => {
      node.style.setProperty('--wow-delay', `${Math.min(idx % 4, 3) * 80}ms`);
    });

    if (reduceMotion || !('IntersectionObserver' in window)) {
      wowRevealNodes.forEach((node) => node.classList.add('is-visible'));
    } else {
      const wowObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            const node = entry.target;
            if (entry.isIntersecting) {
              node.classList.remove('reveal-from-down', 'reveal-from-up');
              node.classList.add(scrollDirection === 'up' ? 'reveal-from-up' : 'reveal-from-down');
              // Restart CSS animation each time the card re-enters viewport.
              node.classList.remove('is-visible');
              window.requestAnimationFrame(() => node.classList.add('is-visible'));
            } else {
              node.classList.remove('is-visible');
            }
          });
        },
        { threshold: 0.25, rootMargin: '0px 0px -8% 0px' },
      );
      wowRevealNodes.forEach((node) => wowObserver.observe(node));
    }
  }

  const revealNodes = [...document.querySelectorAll('.reveal-on-scroll:not(.wow-reveal-card)')];
  if (revealNodes.length) {
    if (reduceMotion || !('IntersectionObserver' in window)) {
      revealNodes.forEach((node) => node.classList.add('is-visible'));
    } else {
      const observer = new IntersectionObserver(
        (entries, obs) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            entry.target.classList.add('is-visible');
            obs.unobserve(entry.target);
          });
        },
        { threshold: 0.18, rootMargin: '0px 0px -6% 0px' },
      );
      revealNodes.forEach((node) => observer.observe(node));
    }
  }

  const detailHero = document.querySelector('[data-card-detail-hero]');
  const detailParallaxTarget = detailHero?.querySelector('.detail-parallax-target');
  if (detailHero && detailParallaxTarget && !reduceMotion) {
    detailHero.addEventListener('pointermove', (event) => {
      const rect = detailHero.getBoundingClientRect();
      const x = ((event.clientX - rect.left) / rect.width) - 0.5;
      const y = ((event.clientY - rect.top) / rect.height) - 0.5;
      const rotateY = x * 8;
      const rotateX = y * -6;
      detailParallaxTarget.style.transform = `rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg) translateY(-4px)`;
    });

    detailHero.addEventListener('pointerleave', () => {
      detailParallaxTarget.style.transform = '';
    });
  }

  const cardInputForm = document.getElementById('cardInputForm');
  const defaultCardPreviewText = cardInputForm?.dataset.defaultCardPreview || 'Card preview';
  const recheckAlertPrefix = cardInputForm?.dataset.recheckAlertPrefix || 'Please confirm the recheck image for position';
  const selectors = document.querySelectorAll('.card-selector');

  selectors.forEach((selector) => {
    selector.addEventListener('change', (event) => {
      const selected = event.target.options[event.target.selectedIndex];
      const previewId = event.target.dataset.preview;
      const previewEl = document.getElementById(previewId);
      const recheckRefId = event.target.dataset.recheckRef;
      const recheckRefEl = document.getElementById(recheckRefId);
      const recheckNameId = event.target.dataset.recheckName;
      const recheckNameEl = document.getElementById(recheckNameId);
      if (!previewEl) return;

      const imageUrl = selected?.dataset?.img || '';
      const cardName = selected?.dataset?.name || defaultCardPreviewText;

      if (imageUrl) {
        previewEl.src = imageUrl;
        previewEl.alt = cardName;
        previewEl.classList.remove('d-none');

        if (recheckRefEl) {
          recheckRefEl.src = imageUrl;
          recheckRefEl.alt = cardName;
          recheckRefEl.classList.remove('d-none');
        }

        if (recheckNameEl) {
          recheckNameEl.textContent = cardName;
        }
      } else {
        previewEl.classList.add('d-none');
        if (recheckRefEl) {
          recheckRefEl.classList.add('d-none');
        }
        if (recheckNameEl) {
          recheckNameEl.textContent = '';
        }
      }

      const positionId = event.target.id.replace('card_', '');
      const panelEl = document.getElementById(`recheck_panel_${positionId}`);
      const uploadedEl = document.getElementById(`uploaded_recheck_${positionId}`);
      const confirmEl = document.getElementById(`recheck_confirm_${positionId}`);
      if (panelEl && uploadedEl && confirmEl) {
        const shouldShow = !uploadedEl.classList.contains('d-none') && imageUrl;
        panelEl.classList.toggle('d-none', !shouldShow);
        confirmEl.required = shouldShow;
      }
    });
  });

  const photoInputs = document.querySelectorAll('.position-photo-input');
  photoInputs.forEach((inputEl) => {
    inputEl.addEventListener('change', (event) => {
      const target = event.target;
      const file = target.files && target.files[0];

      const previewEl = document.getElementById(target.dataset.photoPreview);
      const recheckPanel = document.getElementById(target.dataset.recheckPanel);
      const recheckUploaded = document.getElementById(target.dataset.recheckUploaded);
      const recheckCheckbox = document.getElementById(target.dataset.recheckCheckbox);

      if (!previewEl || !recheckPanel || !recheckUploaded || !recheckCheckbox) return;

      if (!file) {
        previewEl.classList.add('d-none');
        recheckUploaded.classList.add('d-none');
        recheckPanel.classList.add('d-none');
        recheckCheckbox.checked = false;
        recheckCheckbox.required = false;
        return;
      }

      const reader = new FileReader();
      reader.onload = (e) => {
        const src = e.target?.result;
        if (typeof src !== 'string') return;

        previewEl.src = src;
        previewEl.classList.remove('d-none');

        recheckUploaded.src = src;
        recheckUploaded.classList.remove('d-none');

        const positionId = target.id.replace('photo_', '');
        const cardSelector = document.getElementById(`card_${positionId}`);
        const selectedOption = cardSelector?.options[cardSelector.selectedIndex];
        const hasCardSelected = !!selectedOption?.value;

        recheckPanel.classList.toggle('d-none', !hasCardSelected);
        recheckCheckbox.required = hasCardSelected;
      };
      reader.readAsDataURL(file);
    });
  });

  if (cardInputForm) {
    const categoryEl = document.getElementById('id_question_category');
    const subcategoryEl = document.getElementById('id_question_subcategory');
    const mapNode = document.getElementById('question-subcategory-map');
    const mapRaw = mapNode?.textContent;

    if (categoryEl && subcategoryEl && mapRaw) {
      let subcategoryMap = {};
      try {
        subcategoryMap = JSON.parse(mapRaw);
      } catch (_error) {
        subcategoryMap = {};
      }

      const refillSubcategory = () => {
        const selectedCategory = categoryEl.value;
        const options = subcategoryMap[selectedCategory] || [];
        const previousValue = subcategoryEl.value;

        subcategoryEl.innerHTML = '';
        options.forEach((item, idx) => {
          const option = document.createElement('option');
          option.value = item.value;
          option.textContent = item.label;
          if (item.value === previousValue || (!previousValue && idx === 0)) {
            option.selected = true;
          }
          subcategoryEl.appendChild(option);
        });

        if (!subcategoryEl.value && subcategoryEl.options.length > 0) {
          subcategoryEl.options[0].selected = true;
        }
      };

      categoryEl.addEventListener('change', refillSubcategory);
      refillSubcategory();
    }

    cardInputForm.addEventListener('submit', (event) => {
      const requiredChecks = [...cardInputForm.querySelectorAll('.recheck-confirm[required]')];
      const invalid = requiredChecks.find((checkbox) => !checkbox.checked);
      if (!invalid) return;

      event.preventDefault();
      const pos = invalid.dataset.position || '?';
      alert(`${recheckAlertPrefix} ${pos}`);
      invalid.focus();
    });
  }

  const board = document.querySelector('.tarot-board');
  if (board) {
    const columns = [...board.querySelectorAll('.col-md-6')];
    columns.forEach((col) => {
      col.setAttribute('draggable', 'true');
      col.addEventListener('dragstart', () => col.classList.add('dragging'));
      col.addEventListener('dragend', () => col.classList.remove('dragging'));
    });

    board.addEventListener('dragover', (event) => {
      event.preventDefault();
      const dragging = board.querySelector('.dragging');
      if (!dragging) return;

      const siblings = [...board.querySelectorAll('.col-md-6:not(.dragging)')];
      const nextSibling = siblings.find((sibling) => {
        const rect = sibling.getBoundingClientRect();
        return event.clientY <= rect.top + rect.height / 2;
      });

      if (nextSibling) {
        board.insertBefore(dragging, nextSibling);
      } else {
        board.appendChild(dragging);
      }
    });
  }

  const dailyDeck = document.getElementById('dailyDeck');
  if (dailyDeck) {
    const poolNodes = [...document.querySelectorAll('#dailyCardPool > div')];
    const revealPanel = document.getElementById('dailyReveal');
    const revealImage = document.getElementById('dailyRevealImage');
    const revealName = document.getElementById('dailyRevealName');
    const revealThai = document.getElementById('dailyRevealThai');
    const revealKeywords = document.getElementById('dailyRevealKeywords');
    const revealMeaning = document.getElementById('dailyRevealMeaning');
    const revealAdvice = document.getElementById('dailyRevealAdvice');
    const revealDetailLink = document.getElementById('dailyRevealDetailLink');
    const shuffleBtn = document.getElementById('dailyShuffleBtn');
    const resetBtn = document.getElementById('dailyResetBtn');
    const drawLabelPrefix = dailyDeck.dataset.drawLabelPrefix || 'Draw card';
    const detailPattern = dailyDeck.dataset.detailPattern || '/cards/library/999999/';

    const cardsData = poolNodes.map((node) => ({
      id: node.dataset.id,
      name: node.dataset.name,
      thai: node.dataset.thai,
      image: node.dataset.image,
      keywords: node.dataset.keywords,
      meaning: node.dataset.meaning,
      advicePrefix: node.dataset.advicePrefix,
      adviceSuffix: node.dataset.adviceSuffix,
    }));

    const shuffle = (array) => {
      const copy = [...array];
      for (let i = copy.length - 1; i > 0; i -= 1) {
        const j = Math.floor(Math.random() * (i + 1));
        [copy[i], copy[j]] = [copy[j], copy[i]];
      }
      return copy;
    };

    let shuffled = shuffle(cardsData);
    let selected = null;
    let renderingLocked = false;

    const createCardButton = (card, idx) => {
      const el = document.createElement('button');
      el.type = 'button';
      el.className = 'deck-card stack';
      el.style.zIndex = String(idx + 1);
      el.setAttribute('aria-label', `${drawLabelPrefix} ${idx + 1}`);

      el.addEventListener('click', () => {
        if (renderingLocked) return;
        selected = card;

        [...dailyDeck.querySelectorAll('.deck-card')].forEach((btn) => {
          btn.classList.remove('picked', 'revealed');
          btn.style.backgroundImage = '';
          btn.classList.toggle('dimmed', btn !== el);
        });

        const rect = dailyDeck.getBoundingClientRect();
        const pickX = rect.width / 2;
        const pickY = rect.height * 0.34;
        el.style.left = `${pickX}px`;
        el.style.top = `${pickY}px`;
        el.style.transform = 'translate(-50%, -50%) rotate(0deg) scale(1.24)';
        el.classList.add('picked');
        if (card.image) {
          el.style.backgroundImage = `url("${card.image}")`;
          el.classList.add('revealed');
        }

        revealImage.src = card.image;
        revealImage.alt = card.name;
        revealName.textContent = card.name;
        revealThai.textContent = card.thai || '';
        revealKeywords.textContent = card.keywords || '-';
        revealMeaning.textContent = card.meaning || '-';
        const firstKeyword = (card.keywords || '').split(',')[0]?.trim() || card.name;
        revealAdvice.textContent = `${card.advicePrefix} ${firstKeyword} ${card.adviceSuffix}`;
        revealDetailLink.href = detailPattern.replace('999999', card.id);

        revealPanel.classList.remove('d-none');
        revealPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });

      return el;
    };

    const layoutFan = () => {
      const rect = dailyDeck.getBoundingClientRect();
      const total = shuffled.length;
      const centerX = rect.width / 2;
      const baseY = rect.height * 0.92;
      const radius = Math.min(rect.width * 0.45, Math.max(140, baseY - 80));
      const stackX = centerX;
      const stackY = rect.height * 0.88;

      dailyDeck.classList.add('is-spreading');
      renderingLocked = true;

      const buttons = [...dailyDeck.querySelectorAll('.deck-card')];
      buttons.forEach((el, idx) => {
        el.classList.add('stack');
          el.classList.remove('picked', 'dimmed', 'revealed');
          el.style.backgroundImage = '';
        el.style.transitionDelay = '0ms';
        el.style.left = `${stackX + (idx * 0.15)}px`;
        el.style.top = `${stackY - (idx * 0.08)}px`;
        el.style.transform = 'translate(-50%, -50%) rotate(0deg)';
      });

      requestAnimationFrame(() => {
        buttons.forEach((el, idx) => {
          const t = total > 1 ? idx / (total - 1) : 0.5;
          const angleDeg = 200 + (t * 140);
          const angle = (angleDeg * Math.PI) / 180;
          const x = centerX + (Math.cos(angle) * radius);
          const y = baseY + (Math.sin(angle) * radius);

          el.style.transitionDelay = `${idx * 12}ms`;
          el.style.left = `${x}px`;
          el.style.top = `${y}px`;
          el.style.transform = `translate(-50%, -50%) rotate(${angleDeg - 270}deg)`;
          el.classList.remove('stack');
        });
      });

      window.setTimeout(() => {
        renderingLocked = false;
        dailyDeck.classList.remove('is-spreading');
      }, 1200);
    };

    const renderDeck = () => {
      dailyDeck.innerHTML = '';
      shuffled.forEach((card, idx) => {
        dailyDeck.appendChild(createCardButton(card, idx));
      });
      layoutFan();
    };

    shuffleBtn?.addEventListener('click', () => {
      if (renderingLocked) return;
      shuffled = shuffle(cardsData);
      selected = null;
      revealPanel.classList.add('d-none');
      renderDeck();
    });

    resetBtn?.addEventListener('click', () => {
      if (renderingLocked) return;
      selected = null;
      [...dailyDeck.querySelectorAll('.deck-card')].forEach((btn) => {
        btn.classList.remove('picked', 'dimmed', 'revealed');
        btn.style.backgroundImage = '';
      });
      revealPanel.classList.add('d-none');
      layoutFan();
    });

    window.addEventListener('resize', () => {
      if (!selected) {
        layoutFan();
      }
    });

    renderDeck();
  }

  const selfDeck = document.getElementById('selfDeck');
  if (selfDeck) {
    const spreadSelect = document.getElementById('selfSpreadSelect');
    const spreadPool = [...document.querySelectorAll('#selfSpreadPool > div')];
    const cardPool = [...document.querySelectorAll('#selfCardPool > div')];
    const hintEl = document.getElementById('selfReadingHint');
    const progressEl = document.getElementById('selfPickProgress');
    const pickedSection = document.getElementById('selfPickedSection');
    const pickedCountEl = document.getElementById('selfPickedCount');
    const pickedGrid = document.getElementById('selfPickedGrid');
    const summaryEl = document.getElementById('selfSummaryText');
    const shuffleBtn = document.getElementById('selfShuffleBtn');
    const resetBtn = document.getElementById('selfResetBtn');

    const drawLabelPrefix = selfDeck.dataset.drawLabelPrefix || 'Draw card';
    const detailPattern = selfDeck.dataset.detailPattern || '/cards/library/999999/';
    const orientationUpLabel = selfDeck.dataset.orientationUp || 'Upright';
    const orientationRevLabel = selfDeck.dataset.orientationRev || 'Reversed';
    const summaryPrefix = selfDeck.dataset.summaryPrefix || 'Overall reading theme:';
    const summarySuffix = selfDeck.dataset.summarySuffix || 'Use these cards as reflection points for your current question.';
    const finishMessage = selfDeck.dataset.finishMessage || 'Spread complete. Review your cards below.';
    const openDetailLabel = selfDeck.dataset.openDetailLabel || 'Open detail';

    const spreads = spreadPool.map((node) => {
      const positions = [...node.querySelectorAll('span')].map((span) => ({
        name: span.dataset.positionName,
        description: span.dataset.positionDescription,
      }));
      return {
        id: node.dataset.id,
        name: node.dataset.name,
        count: Number(node.dataset.count || 0),
        description: node.dataset.description,
        positions,
      };
    });

    const cardsData = cardPool.map((node) => ({
      id: node.dataset.id,
      name: node.dataset.name,
      thai: node.dataset.thai,
      image: node.dataset.image,
      keywords: node.dataset.keywords,
      meaningUp: node.dataset.meaningUp,
      meaningRev: node.dataset.meaningRev,
    }));

    const shuffle = (array) => {
      const copy = [...array];
      for (let i = copy.length - 1; i > 0; i -= 1) {
        const j = Math.floor(Math.random() * (i + 1));
        [copy[i], copy[j]] = [copy[j], copy[i]];
      }
      return copy;
    };

    let shuffled = shuffle(cardsData);
    let renderingLocked = false;
    let pickedCards = [];
    let activeSpread = spreads.find((s) => s.id === spreadSelect?.value) || spreads[0];

    const updateProgress = () => {
      if (!activeSpread || !progressEl) return;
      progressEl.textContent = `${pickedCards.length} / ${activeSpread.count}`;
      if (pickedCountEl) {
        pickedCountEl.textContent = `${pickedCards.length}/${activeSpread.count}`;
      }
    };

    const updateHint = () => {
      if (!activeSpread || !hintEl) return;
      hintEl.textContent = `${activeSpread.name} - ${activeSpread.description}`;
    };

    const renderPicked = () => {
      if (!pickedSection || !pickedGrid || !summaryEl || !activeSpread) return;
      pickedGrid.innerHTML = '';

      if (!pickedCards.length) {
        pickedSection.classList.add('d-none');
        summaryEl.textContent = '';
        return;
      }

      pickedSection.classList.remove('d-none');

      pickedCards.forEach((pick, idx) => {
        const position = activeSpread.positions[idx] || { name: `#${idx + 1}`, description: '' };
        const orientationLabel = pick.orientation === 'reversed' ? orientationRevLabel : orientationUpLabel;
        const meaning = pick.orientation === 'reversed' ? pick.card.meaningRev : pick.card.meaningUp;

        const col = document.createElement('div');
        col.className = 'col-md-6 col-lg-4';

        const detailUrl = detailPattern.replace('999999', pick.card.id);
        col.innerHTML = `
          <article class="card h-100 border-0 shadow-sm self-picked-card">
            ${pick.card.image ? `<img src="${pick.card.image}" class="card-img-top reading-card-image" alt="${pick.card.name}" loading="lazy">` : ''}
            <div class="card-body p-3">
              <p class="small text-muted mb-1">${position.name}</p>
              <h5 class="mb-1">${pick.card.name}</h5>
              ${pick.card.thai ? `<p class="thai-reading mb-2">${pick.card.thai}</p>` : ''}
              <p class="small mb-2"><strong>${orientationLabel}</strong></p>
              <p class="small mb-2"><strong>${pick.card.keywords || '-'}</strong></p>
              <p class="small mb-2">${meaning || '-'}</p>
              ${position.description ? `<p class="small text-muted mb-2">${position.description}</p>` : ''}
              <a href="${detailUrl}" class="btn btn-sm btn-outline-dark">${openDetailLabel}</a>
            </div>
          </article>
        `;
        pickedGrid.appendChild(col);
      });

      const themes = pickedCards
        .map((pick) => (pick.card.keywords || '').split(',')[0]?.trim())
        .filter(Boolean)
        .slice(0, 5)
        .join(', ');

      summaryEl.textContent = `${summaryPrefix} ${themes || activeSpread.name}. ${summarySuffix}`;
    };

    const layoutFan = () => {
      const rect = selfDeck.getBoundingClientRect();
      const total = shuffled.length;
      const centerX = rect.width / 2;
      const baseY = rect.height * 0.92;
      const radius = Math.min(rect.width * 0.45, Math.max(140, baseY - 80));
      const stackX = centerX;
      const stackY = rect.height * 0.88;

      selfDeck.classList.add('is-spreading');
      renderingLocked = true;

      const buttons = [...selfDeck.querySelectorAll('.deck-card')];
      buttons.forEach((el, idx) => {
        el.classList.add('stack');
        el.classList.remove('picked', 'dimmed', 'revealed');
        el.style.backgroundImage = '';
        el.style.transitionDelay = '0ms';
        el.style.left = `${stackX + (idx * 0.15)}px`;
        el.style.top = `${stackY - (idx * 0.08)}px`;
        el.style.transform = 'translate(-50%, -50%) rotate(0deg)';
      });

      requestAnimationFrame(() => {
        buttons.forEach((el, idx) => {
          const t = total > 1 ? idx / (total - 1) : 0.5;
          const angleDeg = 200 + (t * 140);
          const angle = (angleDeg * Math.PI) / 180;
          const x = centerX + (Math.cos(angle) * radius);
          const y = baseY + (Math.sin(angle) * radius);

          el.style.transitionDelay = `${idx * 10}ms`;
          el.style.left = `${x}px`;
          el.style.top = `${y}px`;
          el.style.transform = `translate(-50%, -50%) rotate(${angleDeg - 270}deg)`;
          el.classList.remove('stack');
        });
      });

      window.setTimeout(() => {
        renderingLocked = false;
        selfDeck.classList.remove('is-spreading');
      }, 1100);
    };

    const createCardButton = (card, idx) => {
      const el = document.createElement('button');
      el.type = 'button';
      el.className = 'deck-card stack';
      el.style.zIndex = String(idx + 1);
      el.setAttribute('aria-label', `${drawLabelPrefix} ${idx + 1}`);
      el.dataset.cardId = card.id;

      el.addEventListener('click', () => {
        if (renderingLocked || !activeSpread) return;
        if (el.dataset.locked === '1') return;
        if (pickedCards.length >= activeSpread.count) return;

        const orientation = Math.random() > 0.5 ? 'upright' : 'reversed';
        pickedCards.push({ card, orientation });
        el.dataset.locked = '1';

        el.classList.add('revealed', 'picked');
        if (card.image) {
          el.style.backgroundImage = `url("${card.image}")`;
        }

        const rect = selfDeck.getBoundingClientRect();
        const pickX = rect.width / 2;
        const pickY = rect.height * 0.34;
        el.style.left = `${pickX}px`;
        el.style.top = `${pickY}px`;
        el.style.transform = 'translate(-50%, -50%) rotate(0deg) scale(1.22)';

        [...selfDeck.querySelectorAll('.deck-card')].forEach((btn) => {
          if (btn !== el && btn.dataset.locked !== '1') {
            btn.classList.add('dimmed');
          }
        });

        updateProgress();
        renderPicked();

        window.setTimeout(() => {
          el.classList.remove('picked');
          el.classList.add('self-locked');
          el.style.zIndex = String(1200 + pickedCards.length);
          if (pickedCards.length >= activeSpread.count && hintEl) {
            hintEl.textContent = finishMessage;
            pickedSection?.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }
        }, 360);
      });

      return el;
    };

    const renderDeck = () => {
      selfDeck.innerHTML = '';
      shuffled.forEach((card, idx) => {
        selfDeck.appendChild(createCardButton(card, idx));
      });
      layoutFan();
      updateProgress();
    };

    const resetReading = () => {
      pickedCards = [];
      if (hintEl) {
        updateHint();
      }
      renderPicked();
      renderDeck();
    };

    spreadSelect?.addEventListener('change', () => {
      activeSpread = spreads.find((s) => s.id === spreadSelect.value) || spreads[0];
      resetReading();
    });

    shuffleBtn?.addEventListener('click', () => {
      if (renderingLocked) return;
      shuffled = shuffle(cardsData);
      resetReading();
    });

    resetBtn?.addEventListener('click', () => {
      if (renderingLocked) return;
      resetReading();
    });

    window.addEventListener('resize', () => {
      if (!pickedCards.length) {
        layoutFan();
      }
    });

    updateHint();
    renderDeck();
  }
});
