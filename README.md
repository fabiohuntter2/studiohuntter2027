# Studio de Gravação Fabio Huntter — Landing Page

Página estática (HTML + CSS + JS puro, sem frameworks) com foco em conversão via WhatsApp.

## Estrutura
- `index.html` — página final (gerada pelo `build.py`, não edite direto).
- `src/index.template.html` — template da página (edite aqui).
- `css/style.css` — estilos, animações e responsividade.
- `js/config.js` — **configurações editáveis**: `WHATSAPP_NUMBER`, mensagens de cada botão e depoimentos reais (`TESTIMONIALS`).
- `js/main.js` — links do WhatsApp, rolagem suave, animações de entrada, galeria.
- `assets/src/` — fotos originais. `assets/img/` — versões AVIF/WebP otimizadas (geradas).
- `assets/brand/` — logo (símbolo e horizontal), favicons e imagem Open Graph.

## Configurar o WhatsApp
Em `js/config.js`, preencha `WHATSAPP_NUMBER` apenas com dígitos (DDI + DDD + número), ex.: `"5598XXXXXXXXX"`.

## Depoimentos
Adicione apenas depoimentos reais e autorizados em `TESTIMONIALS` (`js/config.js`).
Enquanto a lista estiver vazia, a seção mostra espaços reservados.

## Garantia
O texto das condições da garantia fica em `src/index.template.html` (procure por `EDITAR`).

## Rebuild (após trocar fotos ou editar o template)
```
python build.py
```
Requer Python 3 + Pillow (com suporte AVIF).

## Visualizar localmente
```
python -m http.server 5173
```
Abra http://localhost:5173
