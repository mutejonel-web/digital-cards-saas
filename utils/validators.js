const { v4: uuidv4 } = require('uuid');

// Generate unique username from name
const generateUsername = (fullName) => {
  const baseUsername = fullName
    .toLowerCase()
    .replace(/\s+/g, '')
    .replace(/[^a-z0-9]/g, '');
  
  const randomSuffix = Math.random().toString(36).substring(2, 8);
  return `${baseUsername}${randomSuffix}`;
};

// Validate email
const isValidEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

// Validate phone number (basic validation)
const isValidPhone = (phone) => {
  const phoneRegex = /^[+]?[(]?[0-9]{3}[)]?[-\s.]?[0-9]{3}[-\s.]?[0-9]{4,6}$/;
  return phoneRegex.test(phone.replace(/\s/g, ''));
};

// Validate URL
const isValidURL = (url) => {
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
};

// Sanitize input (remove dangerous characters)
const sanitizeInput = (input) => {
  if (typeof input !== 'string') return input;
  return input
    .trim()
    .replace(/[<>\"']/g, '')
    .substring(0, 200); // Limit length
};

// Format phone number
const formatPhoneNumber = (phone) => {
  const cleaned = phone.replace(/\D/g, '');
  return '+' + cleaned;
};

// Generate unique ID
const generateId = () => {
  return uuidv4();
};

// Generate QR code data (URL string for card)
const generateQRData = (cardUrl) => {
  return cardUrl;
};

module.exports = {
  generateUsername,
  isValidEmail,
  isValidPhone,
  isValidURL,
  sanitizeInput,
  formatPhoneNumber,
  generateId,
  generateQRData
};
