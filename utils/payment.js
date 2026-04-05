// Mock payment processor
class PaymentProcessor {
  constructor() {
    this.transactions = [];
  }

  // Process payment (mock)
  async processPayment(paymentData) {
    // Simulate payment processing
    const transactionId = `TXN_${Date.now()}`;
    const transaction = {
      id: transactionId,
      userId: paymentData.userId,
      amount: paymentData.amount,
      currency: paymentData.currency,
      status: 'successful',
      timestamp: new Date().toISOString(),
      method: paymentData.method || 'mock'
    };

    this.transactions.push(transaction);
    
    return {
      success: true,
      transactionId,
      message: 'Payment processed successfully',
      timestamp: transaction.timestamp
    };
  }

  // Verify payment
  async verifyPayment(transactionId) {
    const transaction = this.transactions.find(t => t.id === transactionId);
    return transaction || null;
  }

  // Get transaction history
  getTransactionHistory(userId) {
    return this.transactions.filter(t => t.userId === userId);
  }

  // Refund transaction (mock)
  async refundPayment(transactionId) {
    const transaction = this.transactions.find(t => t.id === transactionId);
    if (transaction) {
      transaction.status = 'refunded';
      return { success: true, message: 'Refund processed' };
    }
    return { success: false, message: 'Transaction not found' };
  }
}

// Real payment integrations would be added here
// Example structure for Flutterwave or MTN MoMo

class FlutterWavePaymentProcessor {
  // TODO: Implement with Flutterwave API
  // https://developer.flutterwave.com/
}

class MTNMoMoPaymentProcessor {
  // TODO: Implement with MTN MoMo API
  // https://momodeveloper.mtn.com/
}

module.exports = {
  PaymentProcessor,
  FlutterWavePaymentProcessor,
  MTNMoMoPaymentProcessor
};
