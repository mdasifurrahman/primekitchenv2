const slides = document.querySelectorAll('.slide');
const dots = document.querySelectorAll('.slider-dot');
const prevBtn = document.getElementById('prevSlide');
const nextBtn = document.getElementById('nextSlide');
let currentSlide = 0;
let slideInterval;

function showSlide(index) {
  slides.forEach(s => s.classList.remove('active'));
  dots.forEach(d => d.classList.remove('active'));
  if (!slides[index]) return;
  slides[index].classList.add('active');
  if (dots[index]) dots[index].classList.add('active');
  currentSlide = index;
}

function nextSlide() { showSlide((currentSlide + 1) % slides.length); }
function prevSlide() { showSlide((currentSlide - 1 + slides.length) % slides.length); }

function startInterval() { slideInterval = setInterval(nextSlide, 5000); }
function resetInterval() { clearInterval(slideInterval); startInterval(); }

if (dots.length) {
  dots.forEach((dot, index) => dot.addEventListener('click', () => { showSlide(index); resetInterval(); }));
}
if (prevBtn) prevBtn.addEventListener('click', () => { prevSlide(); resetInterval(); });
if (nextBtn) nextBtn.addEventListener('click', () => { nextSlide(); resetInterval(); });

if (slides.length) startInterval();
