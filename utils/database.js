const fs = require('fs');
const path = require('path');

const CARDS_FILE = path.join(__dirname, '../data/cards.json');
const SESSIONS_FILE = path.join(__dirname, '../data/sessions.json');

// Initialize data files if they don't exist
const initializeDB = () => {
  if (!fs.existsSync(CARDS_FILE)) {
    fs.writeFileSync(CARDS_FILE, JSON.stringify([], null, 2));
  }
  if (!fs.existsSync(SESSIONS_FILE)) {
    fs.writeFileSync(SESSIONS_FILE, JSON.stringify({}, null, 2));
  }
};

// Get all cards
const getAllCards = () => {
  try {
    const data = fs.readFileSync(CARDS_FILE, 'utf8');
    return JSON.parse(data);
  } catch (error) {
    console.error('Error reading cards:', error);
    return [];
  }
};

// Get card by username/ID
const getCardByUsername = (username) => {
  const cards = getAllCards();
  return cards.find(card => card.username === username);
};

// Get card by ID
const getCardById = (id) => {
  const cards = getAllCards();
  return cards.find(card => card.id === id);
};

// Save card
const saveCard = (card) => {
  try {
    const cards = getAllCards();
    const existingIndex = cards.findIndex(c => c.id === card.id);
    if (existingIndex > -1) {
      cards[existingIndex] = card;
    } else {
      cards.push(card);
    }
    fs.writeFileSync(CARDS_FILE, JSON.stringify(cards, null, 2));
    return card;
  } catch (error) {
    console.error('Error saving card:', error);
    throw error;
  }
};

// Delete card
const deleteCard = (id) => {
  try {
    const cards = getAllCards();
    const filtered = cards.filter(c => c.id !== id);
    fs.writeFileSync(CARDS_FILE, JSON.stringify(filtered, null, 2));
    return true;
  } catch (error) {
    console.error('Error deleting card:', error);
    throw error;
  }
};

// Get user session
const getSession = (userId) => {
  try {
    const data = fs.readFileSync(SESSIONS_FILE, 'utf8');
    const sessions = JSON.parse(data);
    return sessions[userId] || null;
  } catch (error) {
    console.error('Error reading session:', error);
    return null;
  }
};

// Save user session
const saveSession = (userId, sessionData) => {
  try {
    const data = fs.readFileSync(SESSIONS_FILE, 'utf8');
    const sessions = JSON.parse(data);
    sessions[userId] = sessionData;
    fs.writeFileSync(SESSIONS_FILE, JSON.stringify(sessions, null, 2));
    return sessionData;
  } catch (error) {
    console.error('Error saving session:', error);
    throw error;
  }
};

// Clear session
const clearSession = (userId) => {
  try {
    const data = fs.readFileSync(SESSIONS_FILE, 'utf8');
    const sessions = JSON.parse(data);
    delete sessions[userId];
    fs.writeFileSync(SESSIONS_FILE, JSON.stringify(sessions, null, 2));
    return true;
  } catch (error) {
    console.error('Error clearing session:', error);
    throw error;
  }
};

module.exports = {
  initializeDB,
  getAllCards,
  getCardByUsername,
  getCardById,
  saveCard,
  deleteCard,
  getSession,
  saveSession,
  clearSession
};
