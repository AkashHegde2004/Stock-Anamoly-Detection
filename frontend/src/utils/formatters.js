// Utility functions for formatting data

/**
 * Format currency values (legacy: prefix string, default INR rupee symbol)
 */
export const formatCurrency = (value, currency = '₹') => {
  if (value === null || value === undefined) return 'N/A';
  return `${currency}${Number(value).toLocaleString('en-IN', { 
    minimumFractionDigits: 2, 
    maximumFractionDigits: 2 
  })}`;
};

/**
 * Format money using ISO 4217 codes so USD/NSE prices display with the correct symbol.
 */
export const formatMoney = (value, currencyCode = 'INR') => {
  if (value === null || value === undefined) return 'N/A';
  const num = Number(value);
  if (!Number.isFinite(num)) return 'N/A';
  const code = (currencyCode || 'INR').toUpperCase();
  try {
    return new Intl.NumberFormat(code === 'USD' ? 'en-US' : 'en-IN', {
      style: 'currency',
      currency: code,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(num);
  } catch {
    return formatCurrency(num, code === 'USD' ? '$' : '₹');
  }
};

/**
 * Format percentage values
 */
export const formatPercentage = (value, decimals = 2) => {
  if (value === null || value === undefined) return 'N/A';
  const sign = value > 0 ? '+' : '';
  return `${sign}${(value * 100).toFixed(decimals)}%`;
};

/**
 * Format large numbers with appropriate suffixes
 */
export const formatLargeNumber = (value) => {
  if (value === null || value === undefined) return 'N/A';
  
  const num = Number(value);
  if (num >= 1e9) return `${(num / 1e9).toFixed(2)}B`;
  if (num >= 1e6) return `${(num / 1e6).toFixed(2)}M`;
  if (num >= 1e3) return `${(num / 1e3).toFixed(2)}K`;
  return num.toFixed(2);
};

/**
 * Format dates consistently
 */
export const formatDate = (dateString, options = {}) => {
  if (!dateString) return 'N/A';
  
  const defaultOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    ...options
  };
  
  return new Date(dateString).toLocaleDateString('en-IN', defaultOptions);
};

/**
 * Format date for input fields
 */
export const formatDateForInput = (date) => {
  if (!date) return '';
  const d = new Date(date);
  return d.toISOString().split('T')[0];
};

/**
 * Get color based on value (positive/negative)
 */
export const getValueColor = (value, positiveColor = '#28a745', negativeColor = '#dc3545', neutralColor = '#6c757d') => {
  if (value > 0) return positiveColor;
  if (value < 0) return negativeColor;
  return neutralColor;
};

/**
 * Get risk level based on various metrics
 */
export const getRiskLevel = (value, thresholds = { low: 0.5, high: 1.0 }) => {
  if (value <= thresholds.low) return { level: 'Low', color: '#28a745', class: 'success' };
  if (value <= thresholds.high) return { level: 'Moderate', color: '#ffc107', class: 'warning' };
  return { level: 'High', color: '#dc3545', class: 'danger' };
};

/**
 * Get anomaly type display information
 */
export const getAnomalyTypeInfo = (type) => {
  const anomalyTypes = {
    'price_spike': { icon: '📈', color: '#28a745', label: 'Price Spike' },
    'price_crash': { icon: '📉', color: '#dc3545', label: 'Price Crash' },
    'high_volatility': { icon: '⚡', color: '#ffc107', label: 'High Volatility' },
    'volume_shock': { icon: '💥', color: '#17a2b8', label: 'Volume Shock' },
    'trend_breakout': { icon: '🚀', color: '#6f42c1', label: 'Trend Breakout' },
    'trend_breakdown': { icon: '⬇️', color: '#fd7e14', label: 'Trend Breakdown' }
  };
  
  return anomalyTypes[type] || { icon: '❓', color: '#6c757d', label: 'Unknown' };
};

/**
 * Calculate percentage change
 */
export const calculatePercentageChange = (current, previous) => {
  if (!previous || previous === 0) return 0;
  return ((current - previous) / previous) * 100;
};

/**
 * Truncate text with ellipsis
 */
export const truncateText = (text, maxLength = 100) => {
  if (!text || text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
};

/**
 * Validate stock ticker format
 */
export const isValidTicker = (ticker) => {
  // Basic validation for Indian stock tickers
  const pattern = /^[A-Z0-9]+\.(NS|BO)$/;
  return pattern.test(ticker);
};

/**
 * Get default date range (last year)
 */
export const getDefaultDateRange = () => {
  const endDate = new Date();
  const startDate = new Date();
  startDate.setFullYear(endDate.getFullYear() - 1);
  
  return {
    startDate: formatDateForInput(startDate),
    endDate: formatDateForInput(endDate)
  };
};

/**
 * Debounce function for search inputs
 */
export const debounce = (func, wait) => {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
};

/**
 * Generate chart colors
 */
export const generateChartColors = (count) => {
  const baseColors = [
    '#667eea', '#764ba2', '#f093fb', '#f5576c',
    '#4facfe', '#00f2fe', '#43e97b', '#38f9d7',
    '#ffecd2', '#fcb69f', '#a8edea', '#fed6e3'
  ];
  
  const colors = [];
  for (let i = 0; i < count; i++) {
    colors.push(baseColors[i % baseColors.length]);
  }
  return colors;
};

/**
 * Format API error messages
 */
export const formatErrorMessage = (error) => {
  if (error.response?.data?.detail) {
    return error.response.data.detail;
  }
  if (error.response?.data?.message) {
    return error.response.data.message;
  }
  if (error.message) {
    return error.message;
  }
  return 'An unexpected error occurred';
};

/**
 * Check if date is valid
 */
export const isValidDate = (dateString) => {
  const date = new Date(dateString);
  return date instanceof Date && !isNaN(date);
};

/**
 * Get business days between two dates
 */
export const getBusinessDaysBetween = (startDate, endDate) => {
  const start = new Date(startDate);
  const end = new Date(endDate);
  let count = 0;
  
  while (start <= end) {
    const dayOfWeek = start.getDay();
    if (dayOfWeek !== 0 && dayOfWeek !== 6) { // Not Sunday (0) or Saturday (6)
      count++;
    }
    start.setDate(start.getDate() + 1);
  }
  
  return count;
};