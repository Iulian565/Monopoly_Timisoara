// Definim datele pentru cele 40 de căsuțe, în ordinea traseului (începând cu START)
const cellsData = [
    { id: 0, name: "START", type: "corner", description: "Primești 200 bani când treci pe aici." },
    { id: 1, name: "Cetate", type: "property", color: "#8b4513", price: 60, description: "Proprietate cumpărabilă. Max 3 upgrade-uri." },
    { id: 2, name: "Parcul Rozelor", type: "chance", description: "Eveniment: Trage un card (ex: Festival, Bicicletă liberă)." },
    { id: 3, name: "Cetate", type: "property", color: "#8b4513", price: 60, description: "Proprietate cumpărabilă. Max 3 upgrade-uri." },
    { id: 4, name: "Freidorf", type: "tax", description: "Zonă cu taxă: Pericol ridicat. Plătești taxă random." },
    { id: 5, name: "Canalul Bega", type: "transport", description: "Skip: Mergi cu vaporul. Mai dai o dată cu zarul!" },
    { id: 6, name: "Iosefin", type: "property", color: "#87ceeb", price: 100, description: "Proprietate cumpărabilă." },
    { id: 7, name: "Piața Unirii", type: "chance", description: "Primesti 20 de lei de la fiecare jucator." },
    { id: 8, name: "Iosefin", type: "property", color: "#87ceeb", price: 100, description: "Proprietate cumpărabilă." },
    { id: 9, name: "Iosefin", type: "property", color: "#87ceeb", price: 120, description: "Proprietate cumpărabilă." },
    
    { id: 10, name: "Piața Libertății", type: "corner", description: "Taxă porumbei: Plătești 100 bani." },
    
    { id: 11, name: "Fabric", type: "property", color: "#ff1493", price: 140, description: "Proprietate cumpărabilă." },
    { id: 12, name: "Canalul Bega", type: "transport", description: "Skip: Mai dai o dată cu zarul." },
    { id: 13, name: "Fabric", type: "property", color: "#ff1493", price: 140, description: "Proprietate cumpărabilă." },
    { id: 14, name: "Fabric", type: "property", color: "#ff1493", price: 160, description: "Proprietate cumpărabilă." },
    { id: 15, name: "Freidorf", type: "tax", description: "Taxă de drum." },
    { id: 16, name: "Elisabetin", type: "property", color: "#ffa500", price: 180, description: "Proprietate cumpărabilă." },
    { id: 17, name: "Piața Victoriei", type: "chance", description: "Mergi la inchisoare." },
    { id: 18, name: "Elisabetin", type: "property", color: "#ffa500", price: 180, description: "Proprietate cumpărabilă." },
    { id: 19, name: "Elisabetin", type: "property", color: "#ffa500", price: 200, description: "Proprietate cumpărabilă." },
    
    { id: 20, name: "Catedrala Sf 3 Ierarhi", type: "corner", description: "Zonă specială: Zarul te trimite înapoi pentru a admira!" },
    
    { id: 21, name: "Mehala", type: "property", color: "#ff0000", price: 220, description: "Proprietate cumpărabilă." },
    { id: 22, name: "Parcul Copiilor", type: "chance", description: "Primesti o carte de eliberare de la inchisoare." },
    { id: 23, name: "Mehala", type: "property", color: "#ff0000", price: 220, description: "Proprietate cumpărabilă." },
    { id: 24, name: "Mehala", type: "property", color: "#ff0000", price: 240, description: "Proprietate cumpărabilă." },
    { id: 25, name: "Canalul Bega", type: "transport", description: "Skip: Mergi cu vaporul." },
    { id: 26, name: "Complex", type: "property", color: "#ffff00", price: 260, description: "Proprietate cumpărabilă." },
    { id: 27, name: "Complex", type: "property", color: "#ffff00", price: 260, description: "Proprietate cumpărabilă." },
    { id: 28, name: "Aquatim", type: "tax", description: "Platesti o taxa de 50 de lei pe apa." },
    { id: 29, name: "Complex", type: "property", color: "#ffff00", price: 280, description: "Proprietate cumpărabilă." },
    
    { id: 30, name: "Penitenciar", type: "corner", description: "Rămâi la inchisoare!" },
    
    { id: 31, name: "Centru", type: "property", color: "#008000", price: 300, description: "Proprietate cumpărabilă." },
    { id: 32, name: "Centru", type: "property", color: "#008000", price: 300, description: "Proprietate cumpărabilă." },
    { id: 33, name: "Parcul Rozelor", type: "chance", description: "Eveniment local." },
    { id: 34, name: "Centru", type: "property", color: "#008000", price: 320, description: "Proprietate cumpărabilă." },
    { id: 35, name: "Canalul Bega", type: "transport", description: "Skip: Mergi cu vaporul." },
    { id: 36, name: "Palatul Culturii", type: "chance", description: "Eveniment local, stai o tura in aglomeratie." },
    { id: 37, name: "Giroc", type: "property", color: "#0000ff", price: 350, description: "Proprietate cumpărabilă." },
    { id: 38, name: "PPC", type: "tax", description: "Platesti o taxa de 100 de lei la electricitate." },
    { id: 39, name: "Giroc", type: "property", color: "#0000ff", price: 400, description: "Proprietate cumpărabilă." }
];

const boardElement = document.getElementById('board');
const infoPanel = document.getElementById('info-panel');

// Funcție pentru a calcula poziția pe grila 11x11
function getGridPosition(index) {
    if (index >= 0 && index <= 10) return { row: 11, col: 11 - index }; // Jos (De la Dreapta la Stânga)
    if (index >= 11 && index <= 20) return { row: 11 - (index - 10), col: 1 }; // Stânga (De Jos în Sus)
    if (index >= 21 && index <= 30) return { row: 1, col: 1 + (index - 20) }; // Sus (De la Stânga la Dreapta)
    if (index >= 31 && index <= 39) return { row: 1 + (index - 30), col: 11 }; // Dreapta (De Sus în Jos)
}

// Generăm celulele
cellsData.forEach((cell, index) => {
    const div = document.createElement('div');
    div.classList.add('cell');
    
    // Setăm coordonatele CSS Grid
    const pos = getGridPosition(index);
    div.style.gridRow = pos.row;
    div.style.gridColumn = pos.col;

    // Adăugăm stiluri specifice
    if (cell.type === 'corner') {
        div.classList.add('corner');
    }
    
    // Conținutul celulei
    let innerHTML = `<strong>${cell.name}</strong>`;
    if (cell.type === 'property' && cell.color) {
        // Bara de culoare pentru proprietăți
        innerHTML = `<div class="color-bar" style="background-color: ${cell.color};"></div>` + innerHTML;
    }
    if (cell.price) {
        innerHTML += `<br><span>${cell.price} lei</span>`;
    }
    
    div.innerHTML = innerHTML;

    // Eveniment de click pentru afișarea regulilor
    div.addEventListener('click', () => {
        infoPanel.innerHTML = `
            <h3 style="color: ${cell.color || '#333'}">${cell.name}</h3>
            <hr style="margin: 10px 0;">
            <p><strong>Tip:</strong> ${cell.type.toUpperCase()}</p>
            <p>${cell.description}</p>
            ${cell.price ? `<p><strong>Preț:</strong> ${cell.price} bani</p>` : ''}
        `;
    });

    boardElement.appendChild(div);
});
