const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const fs = require('fs');
const path = require('path');
require('dotenv').config();

const { errorHandler, validateRequest, corsOptions } = require('../middleware/errorHandler');
const {
  initializeDB,
  getAllCards,
  getCardByUsername,
  getCardById,
  saveCard,
  deleteCard
} = require('../utils/database');
const {
  generateUsername,
  generateId,
  sanitizeInput,
  isValidEmail,
  isValidPhone,
  isValidURL
} = require('../utils/validators');

const cardRoutes = require('./routes/cards');
const adminRoutes = require('./routes/admin');

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors(corsOptions));
app.use(bodyParser.json({ limit: '10mb' }));
app.use(bodyParser.urlencoded({ limit: '10mb', extended: true }));
app.use(validateRequest);
app.use(express.static(path.join(__dirname, '../public')));

// Ensure data directory exists
if (!fs.existsSync(path.join(__dirname, '../data'))) {
  fs.mkdirSync(path.join(__dirname, '../data'), { recursive: true });
}

// Initialize database
initializeDB();

// Routes
app.use('/api/cards', cardRoutes);
app.use('/api/admin', adminRoutes);

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'ok', message: 'Server is running' });
});

// Get card by username (render HTML)
app.get('/card/:username', (req, res) => {
  try {
    const { username } = req.params;
    const card = getCardByUsername(username);

    if (!card) {
      return res.status(404).send('<h1>Card not found</h1>');
    }

    // Read template
    let html = fs.readFileSync(
      path.join(__dirname, '../templates/card.html'),
      'utf8'
    );

    // Replace placeholders
    html = html.replace(/{{FULL_NAME}}/g, sanitizeInput(card.fullName || ''));
    html = html.replace(/{{JOB_TITLE}}/g, sanitizeInput(card.jobTitle || ''));
    html = html.replace(/{{PHONE}}/g, sanitizeInput(card.phone || ''));
    html = html.replace(/{{PHONE_DIGITS}}/g, card.phone?.replace(/\D/g, '') || '');
    html = html.replace(/{{EMAIL}}/g, sanitizeInput(card.email || ''));
    html = html.replace(/{{WEBSITE}}/g, sanitizeInput(card.website || ''));
    html = html.replace(/{{PROFILE_IMAGE}}/g, card.profileImage ? `/uploads/${card.profileImage}` : '');
    html = html.replace(/{{#PROFILE_IMAGE}}/g, card.profileImage ? '' : '<!--');
    html = html.replace(/{{\/PROFILE_IMAGE}}/g, card.profileImage ? '' : '-->');
    html = html.replace(/{{#PHONE}}/g, card.phone ? '' : '<!--');
    html = html.replace(/{{\/PHONE}}/g, card.phone ? '' : '-->');
    html = html.replace(/{{#EMAIL}}/g, card.email ? '' : '<!--');
    html = html.replace(/{{\/EMAIL}}/g, card.email ? '' : '-->');
    html = html.replace(/{{#WEBSITE}}/g, card.website ? '' : '<!--');
    html = html.replace(/{{\/WEBSITE}}/g, card.website ? '' : '-->');

    res.send(html);
  } catch (error) {
    console.error('Error rendering card:', error);
    res.status(500).send('<h1>Error loading card</h1>');
  }
});

// 404 Handler
app.use((req, res) => {
  res.status(404).json({ error: 'Route not found' });
});

// Error handling
app.use(errorHandler);

// Start server
app.listen(PORT, () => {
  console.log(`🚀 Server running on http://localhost:${PORT}`);
  console.log(`📇 Card route: http://localhost:${PORT}/card/:username`);
  console.log(`📊 Admin panel: http://localhost:${PORT}/api/admin/cards`);
});

module.exports = app;
