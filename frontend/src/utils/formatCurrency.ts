export function formatCurrency(amount: number, currency: string = 'INR'): string {
  const cur = (currency || 'INR').toUpperCase();
  if (cur === 'INR') {
    return `₹${new Intl.NumberFormat('en-IN', {
      maximumFractionDigits: 0,
    }).format(Math.round(amount))}`;
  }
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: cur,
    maximumFractionDigits: 0,
  }).format(amount);
}
