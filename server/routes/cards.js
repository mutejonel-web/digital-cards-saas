const express = require('express');
const router = express.Router();
const fs = require('fs');
const path = require('path');
const multer = require('multer');

const {
  getAllCards,
  getCardById,
  saveCard,
  deleteCard,
  getSession,
  saveSession,
  clearSession
} = require('../../utils/database');
const {
  generateUsername,
  generateId,
  sanitizeInput,
  isValidEmail,
  isValidPhone
} = require('../../utils/validators');
const { PaymentProcessor } = require('../../utils/payment');

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = path.join(__dirname, '../../uploads');
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true });
    }
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1e9);
    cb(null, uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({
  storage: storage,
  limits: { fileSize: parseInt(process.env.MAX_FILE_SIZE) || 5242880 },
  fileFilter: (req, file, cb) => {
    const allowedMimes = ['image/jpeg', 'image/png', 'image/gif'];
    if (allowedMimes.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new Error('Invalid file type. Only JPEG, PNG, and GIF allowed.'));
    }
  }
});

const paymentProcessor = new PaymentProcessor();

// POST /api/cards/create - Create a new card
router.post('/create', upload.single('profileImage'), async (req, res) => {
  try {
    const { fullName, jobTitle, phone, email, website } = req.body;
    const userId = req.body.userId || 'anonymous';

    // Validate required fields
    if (!fullName) {
      return res.status(400).json({ error: 'Full name is required' });
    }

    // Validate optional fields if provided
    if (email && !isValidEmail(email)) {
      return res.status(400).json({ error: 'Invalid email address' });
    }
    if (phone && !isValidPhone(phone)) {
      return res.status(400).json({ error: 'Invalid phone number' });
    }

    // Generate card data
    const cardId = generateId();
    const username = generateUsername(fullName);
    const profileImage = req.file ? req.file.filename : null;

    const card = {
      id: cardId,
      username,
      fullName: sanitizeInput(fullName),
      jobTitle: sanitizeInput(jobTitle || ''),
      phone: sanitizeInput(phone || ''),
      email: sanitizeInput(email || ''),
      website: sanitizeInput(website || ''),
      profileImage,
      userId,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      visits: 0,
      paid: false
    };

    // Save card
    saveCard(card);

    // Clear session
    clearSession(userId);

    res.status(201).json({
      success: true,
      message: 'Card created successfully',
      card: {
        id: card.id,
        username: card.username,
        url: `${process.env.HOSTED_DOMAIN || 'http://localhost:5000'}/card/${card.username}`
      }
    });
  } catch (error) {
    console.error('Error creating card:', error);
    res.status(500).json({ error: 'Failed to create card' });
  }
});

// GET /api/cards - Get all cards (paginated)
router.get('/', (req, res) => {
  try {
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 10;
    const skip = (page - 1) * limit;

    const cards = getAllCards();
    const total = cards.length;
    const paginatedCards = cards.slice(skip, skip + limit);

    res.json({
      success: true,
      data: paginatedCards,
      pagination: {
        page,
        limit,
        total,
        pages: Math.ceil(total / limit)
      }
    });
  } catch (error) {
    console.error('Error fetching cards:', error);
    res.status(500).json({ error: 'Failed to fetch cards' });
  }
});

// GET /api/cards/:id - Get single card by ID
router.get('/:id', (req, res) => {
  try {
    const card = getCardById(req.params.id);
    if (!card) {
      return res.status(404).json({ error: 'Card not found' });
    }
    res.json({ success: true, data: card });
  } catch (error) {
    console.error('Error fetching card:', error);
    res.status(500).json({ error: 'Failed to fetch card' });
  }
});

// PUT /api/cards/:id - Update card
router.put('/:id', upload.single('profileImage'), (req, res) => {
  try {
    const card = getCardById(req.params.id);
    if (!card) {
      return res.status(404).json({ error: 'Card not found' });
    }

    // Update fields
    if (req.body.fullName) card.fullName = sanitizeInput(req.body.fullName);
    if (req.body.jobTitle) card.jobTitle = sanitizeInput(req.body.jobTitle);
    if (req.body.phone) card.phone = sanitizeInput(req.body.phone);
    if (req.body.email) card.email = sanitizeInput(req.body.email);
    if (req.body.website) card.website = sanitizeInput(req.body.website);
    if (req.file) card.profileImage = req.file.filename;

    card.updatedAt = new Date().toISOString();

    saveCard(card);
    res.json({ success: true, message: 'Card updated', data: card });
  } catch (error) {
    console.error('Error updating card:', error);
    res.status(500).json({ error: 'Failed to update card' });
  }
});

// DELETE /api/cards/:id - Delete card
router.delete('/:id', (req, res) => {
  try {
    const card = getCardById(req.params.id);
    if (!card) {
      return res.status(404).json({ error: 'Card not found' });
    }

    // Delete profile image if exists
    if (card.profileImage) {
      const imagePath = path.join(__dirname, '../../uploads', card.profileImage);
      try {
        fs.unlinkSync(imagePath);
      } catch (err) {
        console.warn('Could not delete image file');
      }
    }

    deleteCard(req.params.id);
    res.json({ success: true, message: 'Card deleted' });
  } catch (error) {
    console.error('Error deleting card:', error);
    res.status(500).json({ error: 'Failed to delete card' });
  }
});

// POST /api/cards/:id/visit - Track card visit
router.post('/:id/visit', (req, res) => {
  try {
    const card = getCardById(req.params.id);
    if (!card) {
      return res.status(404).json({ error: 'Card not found' });
    }

    card.visits = (card.visits || 0) + 1;
    saveCard(card);

    res.json({ success: true, visits: card.visits });
  } catch (error) {
    console.error('Error tracking visit:', error);
    res.status(500).json({ error: 'Failed to track visit' });
  }
});

// POST /api/cards/session - Save user session
router.post('/session/:userId', (req, res) => {
  try {
    const { userId } = req.params;
    const sessionData = req.body;

    saveSession(userId, sessionData);
    res.json({ success: true, message: 'Session saved' });
  } catch (error) {
    console.error('Error saving session:', error);
    res.status(500).json({ error: 'Failed to save session' });
  }
});

// GET /api/cards/session/:userId - Get user session
router.get('/session/:userId', (req, res) => {
  try {
    const { userId } = req.params;
    const session = getSession(userId);

    if (!session) {
      return res.status(404).json({ error: 'Session not found' });
    }

    res.json({ success: true, data: session });
  } catch (error) {
    console.error('Error fetching session:', error);
    res.status(500).json({ error: 'Failed to fetch session' });
  }
});

// POST /api/cards/payment/process - Process payment (mock)
router.post('/payment/process', async (req, res) => {
  try {
    const { userId, amount, currency, method } = req.body;

    if (!process.env.PAYMENT_ENABLED || process.env.PAYMENT_ENABLED === 'false') {
      return res.status(400).json({ error: 'Payment processing disabled' });
    }

    const result = await paymentProcessor.processPayment({
      userId,
      amount: amount || parseFloat(process.env.PAYMENT_AMOUNT || 5.00),
      currency: currency || process.env.PAYMENT_CURRENCY || 'USD',
      method
    });

    res.json({ success: true, ...result });
  } catch (error) {
    console.error('Error processing payment:', error);
    res.status(500).json({ error: 'Payment processing failed' });
  }
});

module.exports = router;
