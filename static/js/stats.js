function animateStats() {
  const statNumbers = document.querySelectorAll('.client-stat-number');
  statNumbers.forEach(stat => {
    const target = parseFloat(stat.getAttribute('data-count') || '');
    if (!target) return;

    const text = stat.textContent.trim();
    const isDecimal = text.includes('.');
    const hasSlash = text.includes('/');
    const suffix = hasSlash ? '/' + text.split('/')[1] : (text.endsWith('+') ? '+' : '');

    let count = 0;
    const increment = target / 50;

    const updateCount = () => {
      count += increment;
      if (count < target) {
        stat.textContent = isDecimal ? count.toFixed(1) + (hasSlash ? suffix : '') : Math.floor(count) + suffix;
        setTimeout(updateCount, 50);
      } else {
        stat.textContent = isDecimal ? target.toFixed(1) + (hasSlash ? suffix : '') : Math.floor(target) + suffix;
      }
    };
    updateCount();
  });
}

const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      animateStats();
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.5 });

const section = document.querySelector('.happy-clients');
if (section) observer.observe(section);
