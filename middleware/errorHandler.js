// Error handling middleware
const errorHandler = (err, req, res, next) => {
  console.error('Error:', err);
  
  const statusCode = err.statusCode || 500;
  const message = err.message || 'Internal Server Error';
  
  res.status(statusCode).json({
    success: false,
    error: message,
    ...(process.env.NODE_ENV === 'development' && { stack: err.stack })
  });
};

// Request validation middleware
const validateRequest = (req, res, next) => {
  // Log request
  console.log(`${req.method} ${req.path}`, req.body || req.query);
  next();
};

// CORS middleware (can be imported from cors package)
const corsOptions = {
  origin: process.env.NODE_ENV === 'production' 
    ? ['https://yourdomain.com'] 
    : ['http://localhost:3000', 'http://localhost:5000'],
  credentials: true,
  optionsSuccessStatus: 200
};

module.exports = {
  errorHandler,
  validateRequest,
  corsOptions
};
