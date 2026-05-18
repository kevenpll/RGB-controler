document.addEventListener('DOMContentLoaded', () => {
    const btnLigar = document.getElementById('btn-ligar');
    const btnDesligar = document.getElementById('btn-desligar');
    const btnMonitor = document.getElementById('btn-monitor');
    const btnTv = document.getElementById('btn-tv');

    function setBtnLoading(btn, isLoading, loadingText = 'PROCESSANDO...') {
        if (!btn) return;
        
        if (isLoading) {
            // Salva o texto original
            btn.dataset.originalText = btn.querySelector('.label').innerText;
            btn.querySelector('.label').innerText = loadingText;
            btn.classList.add('loading');
            
            // Evita cliques duplos desativando a interação
            if (btn === btnLigar || btn === btnDesligar) {
                if (btnLigar) btnLigar.style.pointerEvents = 'none';
                if (btnDesligar) btnDesligar.style.pointerEvents = 'none';
            } else {
                if (btnMonitor) btnMonitor.style.pointerEvents = 'none';
                if (btnTv) btnTv.style.pointerEvents = 'none';
            }
        } else {
            // Restaura o texto original
            if (btn.dataset.originalText) {
                btn.querySelector('.label').innerText = btn.dataset.originalText;
            }
            btn.classList.remove('loading');
            
            // Reativa a interação
            if (btn === btnLigar || btn === btnDesligar) {
                if (btnLigar) btnLigar.style.pointerEvents = 'auto';
                if (btnDesligar) btnDesligar.style.pointerEvents = 'auto';
            } else {
                if (btnMonitor) btnMonitor.style.pointerEvents = 'auto';
                if (btnTv) btnTv.style.pointerEvents = 'auto';
            }
        }
    }

    function toggleLuz(action) {
        const btn = action === 'ligar' ? btnLigar : btnDesligar;
        setBtnLoading(btn, true, 'CARREGANDO...');

        fetch('/api/toggle', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ action: action })
        })
        .then(res => res.json())
        .then(data => {
            setBtnLoading(btn, false);
            if (data.error) {
                alert('Erro: ' + data.error);
            } else {
                if (action === 'ligar') {
                    btnLigar.classList.add('active');
                    btnDesligar.classList.remove('active');
                } else {
                    btnDesligar.classList.add('active');
                    btnLigar.classList.remove('active');
                }
            }
        })
        .catch(err => {
            setBtnLoading(btn, false);
            console.error('Erro:', err);
            alert('Falha de conexão com o servidor.');
        });
    }

    function toggleDisplay(action) {
        const btn = action === 'monitor' ? btnMonitor : btnTv;
        setBtnLoading(btn, true, 'ALTERANDO...');

        fetch('/api/display', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ action: action })
        })
        .then(res => res.json())
        .then(data => {
            setBtnLoading(btn, false);
            if (data.error) {
                alert('Erro: ' + data.error);
            } else {
                if (action === 'monitor') {
                    btnMonitor.classList.add('active');
                    btnTv.classList.remove('active');
                } else {
                    btnTv.classList.add('active');
                    btnMonitor.classList.remove('active');
                }
            }
        })
        .catch(err => {
            setBtnLoading(btn, false);
            console.error('Erro:', err);
            alert('Falha de conexão com o servidor.');
        });
    }

    if (btnLigar) btnLigar.addEventListener('click', () => toggleLuz('ligar'));
    if (btnDesligar) btnDesligar.addEventListener('click', () => toggleLuz('desligar'));
    if (btnMonitor) btnMonitor.addEventListener('click', () => toggleDisplay('monitor'));
    if (btnTv) btnTv.addEventListener('click', () => toggleDisplay('tv'));
});
