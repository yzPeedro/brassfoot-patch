/* Pix voluntário: o payload e a matriz QR são constantes, gerados localmente.
   Sem bibliotecas remotas, cookies, analytics ou chamadas a provedores financeiros. */
(() => {
  'use strict';
  const PIX = '00020126950014BR.GOV.BCB.PIX0136dd20e247-c861-44a1-9a21-2ddb827465e90233Ajuda simbolica do Patch Brasfoot5204000053039865802BR5925Pedro Henrique Pessoa Cru6009SAO PAULO62140510pwfDIayXeh63041A07';
  // Matriz 61x61 com quiet zone 4, QR Code em nível M. Cada bit é um módulo.
  const QR_SIZE = 65;
  const QR_BITS = 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/t4a08xvP4BBYbLheTSQQC6fUATORMugF1j4ij1OJdALp9pj5DiS6AQRhm8WdxEEA/qqqqqqqv4AAVVVxw8EAAC3abS+csalgFTrxk+guunAKaHIKJNf1KAOmP/hFCUYoAY5WNjFUwEIAkH0KWbW4+gCD6pkXOvAzAABnMkFoFsVALfNLPOFfqKAUl0GJhyvJkABlPtEirn4gBUFKx+hcp+wCeL2VtIJfPAG7K4M2kuG3AF5eadD1c4SALLmCAj2EqAAm9TWMApAlIBsyoYIw444AA/p4r/VbD6AERwe1HSdMWAJqhRqqzHKoANHmsMaaJREA//SQ/k6K/gBkCz8DmcjygAqqTpVZqZDAADY+JvEmlMACuYAYDUp/EAMhIB3ZFE/oAq1KA4X4UHgAqGycwi+CagCX5fJ5R7AJADCFC4rodfFAHvHhwySS7qAavpatpJjBEAYsPcTj8CAgAWrlKubUguwBfhFjWl7ZWAH68tdhusOlAKbWOkNibyGAfFdL4FAB1IAAnyRPho0+YAAXoSRRcxGAD+tOLrY12oAEF1tFH0VseALo+GD6SO/8AXXCgEh4NaIAuvRZwz9CkgBBJyCwjRR4QD+u7gbQaP6AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==';
  const qrTarget = document.getElementById('pix-qr');
  const openButton = document.getElementById('pix-open');
  const floatingButton = document.getElementById('pix-floating');
  const dialog = document.getElementById('pix-dialog');
  const closeButton = document.getElementById('pix-close');
  const copyButton = document.getElementById('pix-copy');
  const copyStatus = document.getElementById('pix-copy-status');
  if (!qrTarget || !dialog || !openButton || !floatingButton || !closeButton || !copyButton || !copyStatus) return;

  const bytes = Uint8Array.from(atob(QR_BITS), char => char.charCodeAt(0));
  if (bytes.length !== Math.ceil(QR_SIZE * QR_SIZE / 8)) return;
  const bit = (x, y) => {
    const index = y * QR_SIZE + x;
    return !!(bytes[index >> 3] & (1 << (7 - (index & 7))));
  };
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', '0 0 65 65');
  svg.setAttribute('width', '260');
  svg.setAttribute('height', '260');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', 'QR Code Pix voluntário para apoiar o projeto');
  const background = document.createElementNS(ns, 'rect');
  background.setAttribute('width', '65');
  background.setAttribute('height', '65');
  background.setAttribute('fill', '#ffffff');
  svg.appendChild(background);
  let paths = '';
  for (let y = 0; y < QR_SIZE; y++) {
    for (let x = 0; x < QR_SIZE;) {
      if (!bit(x, y)) { x++; continue; }
      const start = x;
      while (x < QR_SIZE && bit(x, y)) x++;
      paths += 'M' + start + ' ' + y + 'h' + (x - start) + 'v1h-' + (x - start) + 'z';
    }
  }
  const modules = document.createElementNS(ns, 'path');
  modules.setAttribute('d', paths);
  modules.setAttribute('fill', '#101010');
  svg.appendChild(modules);
  qrTarget.replaceChildren(svg);

  // Rodapé e botão flutuante abrem exatamente o mesmo modal e compartilham Pix.
  const openPixDialog = () => {
    copyStatus.textContent = '';
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
  };
  openButton.addEventListener('click', openPixDialog);
  floatingButton.addEventListener('click', openPixDialog);

  // Evita dois CTAs simultâneos: esconde o flutuante quando o Pix do
  // rodapé entra na área visível. O atributo hidden remove-o do teclado.
  const updateFloating = footerPixVisible => {
    floatingButton.hidden = footerPixVisible;
  };
  const fallbackVisibility = () => {
    const rect = openButton.getBoundingClientRect();
    updateFloating(rect.top < window.innerHeight && rect.bottom > 0);
  };
  if (typeof IntersectionObserver === 'function') {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.target === openButton) updateFloating(entry.isIntersecting);
      }
    }, {threshold: 0.01});
    observer.observe(openButton);
  } else {
    window.addEventListener('scroll', fallbackVisibility, {passive: true});
    window.addEventListener('resize', fallbackVisibility);
    fallbackVisibility();
  }
  closeButton.addEventListener('click', () => {
    if (typeof dialog.close === 'function') dialog.close();
    else dialog.removeAttribute('open');
  });
  dialog.addEventListener('click', event => {
    if (event.target === dialog) {
      if (typeof dialog.close === 'function') dialog.close();
      else dialog.removeAttribute('open');
    }
  });
  const copyFallback = () => {
    const buffer = document.createElement('textarea');
    buffer.value = PIX;
    buffer.setAttribute('readonly', '');
    buffer.style.position = 'fixed';
    buffer.style.opacity = '0';
    dialog.appendChild(buffer);
    buffer.select();
    let copied = false;
    try { copied = document.execCommand('copy'); } catch { copied = false; }
    buffer.remove();
    return copied;
  };
  copyButton.addEventListener('click', async () => {
    let copied = false;
    try {
      await navigator.clipboard.writeText(PIX);
      copied = true;
    } catch {
      copied = copyFallback();
    }
    copyStatus.textContent = copied ? 'Código Pix copiado.' : 'Não foi possível copiar. Use o QR Code.';
  });
})();
