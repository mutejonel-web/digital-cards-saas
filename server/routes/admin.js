const express = require('express');
const router = express.Router();

const { getAllCards } = require('../../utils/database');

// Simple admin authentication middleware
const adminAuth = (req, res, next) => {
  const password = req.query.password || req.body.password;
  if (password !== process.env.ADMIN_PASSWORD) {
    return res.status(403).json({ error: 'Unauthorized' });
  }
  next();
};

// GET /api/admin/cards - List all cards
router.get('/cards', adminAuth, (req, res) => {
  try {
    const cards = getAllCards();
    const stats = {
      totalCards: cards.length,
      totalVisits: cards.reduce((sum, card) => sum + (card.visits || 0), 0),
      averageVisits: cards.length > 0 
        ? Math.round(cards.reduce((sum, card) => sum + (card.visits || 0), 0) / cards.length)
        : 0,
      paidCards: cards.filter(c => c.paid).length
    };

    res.json({
      success: true,
      stats,
      cards: cards.map(card => ({
        id: card.id,
        username: card.username,
        fullName: card.fullName,
        jobTitle: card.jobTitle,
        email: card.email,
        visits: card.visits || 0,
        createdAt: card.createdAt,
        url: `${process.env.HOSTED_DOMAIN || 'http://localhost:5000'}/card/${card.username}`
      }))
    });
  } catch (error) {
    console.error('Error fetching admin data:', error);
    res.status(500).json({ error: 'Failed to fetch data' });
  }
});

// GET /api/admin/stats - Get statistics
router.get('/stats', adminAuth, (req, res) => {
  try {
    const cards = getAllCards();
    const stats = {
      totalCards: cards.length,
      totalVisits: cards.reduce((sum, card) => sum + (card.visits || 0), 0),
      cardsCreatedToday: cards.filter(
        card => new Date(card.createdAt).toDateString() === new Date().toDateString()
      ).length,
      topCards: cards
        .sort((a, b) => (b.visits || 0) - (a.visits || 0))
        .slice(0, 5)
        .map(card => ({
          username: card.username,
          fullName: card.fullName,
          visits: card.visits || 0
        }))
    };

    res.json({ success: true, stats });
  } catch (error) {
    console.error('Error calculating stats:', error);
    res.status(500).json({ error: 'Failed to calculate stats' });
  }
});

module.exports = router;
