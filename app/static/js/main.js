/* Argon Bhujel Portfolio — Multi-page Interactions */

(function () {
  'use strict';

  const navbar = document.getElementById('navbar');
  const hamburger = document.getElementById('hamburger');
  const navLinks = document.getElementById('navLinks');
  const scrollProgress = document.getElementById('scrollProgress');
  const backToTop = document.getElementById('backToTop');
  const contactForm = document.getElementById('contactForm');
  const formStatus = document.getElementById('formStatus');
  const lightbox = document.getElementById('lightbox');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxClose = document.getElementById('lightboxClose');
  const lightboxPrev = document.getElementById('lightboxPrev');
  const lightboxNext = document.getElementById('lightboxNext');
  const galleryItems = document.querySelectorAll('.gallery-item');
  const downloadCv = document.getElementById('downloadCv');

  const galleryImages = Array.from(galleryItems).map((item) => {
    const img = item.querySelector('img');
    return { src: img.src, alt: img.alt };
  });
  let currentLightboxIndex = 0;

  function setActiveNav() {
    const path = window.location.pathname.split('/').pop() || 'index.html';
    const page = path === '' || path === '/' ? 'index.html' : path;
    document.querySelectorAll('.nav-link').forEach((link) => {
      link.classList.remove('active');
      const href = link.getAttribute('href');
      if (!href) return;
      const linkPage = href.split('/').pop().split('#')[0];
      if (linkPage === page || (page === 'index.html' && (linkPage === '' || linkPage === 'index.html' || linkPage === 'index.html'))) {
        link.classList.add('active');
      }
      if (page === 'index.html' && (href === 'index.html' || href === './' || href === '/')) {
        link.classList.add('active');
      }
    });
  }
  setActiveNav();

  function updateNavbar() {
    if (navbar) navbar.classList.toggle('scrolled', window.scrollY > 40);
  }
  function updateScrollProgress() {
    const scrollTop = window.scrollY;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    const progress = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
    if (scrollProgress) scrollProgress.style.width = progress + '%';
  }
  function updateBackToTop() {
    if (backToTop) backToTop.classList.toggle('visible', window.scrollY > 400);
  }

  if (hamburger && navLinks) {
    hamburger.addEventListener('click', () => {
      const isOpen = navLinks.classList.toggle('open');
      hamburger.classList.toggle('active', isOpen);
      hamburger.setAttribute('aria-expanded', isOpen);
      document.body.style.overflow = isOpen ? 'hidden' : '';
    });
    navLinks.querySelectorAll('.nav-link').forEach((link) => {
      link.addEventListener('click', () => {
        navLinks.classList.remove('open');
        hamburger.classList.remove('active');
        hamburger.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      });
    });
    document.addEventListener('click', (e) => {
      if (navLinks.classList.contains('open') && !navLinks.contains(e.target) && !hamburger.contains(e.target)) {
        navLinks.classList.remove('open');
        hamburger.classList.remove('active');
        hamburger.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
      }
    });
  }

  const revealObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          revealObserver.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
  );
  document.querySelectorAll('.reveal').forEach((el) => revealObserver.observe(el));

  let ticking = false;
  window.addEventListener('scroll', () => {
    if (!ticking) {
      requestAnimationFrame(() => {
        updateNavbar();
        updateScrollProgress();
        updateBackToTop();
        ticking = false;
      });
      ticking = true;
    }
  });
  updateNavbar();
  updateScrollProgress();
  updateBackToTop();

  if (backToTop) {
    backToTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  function openLightbox(index) {
    if (!lightbox || !galleryImages.length) return;
    currentLightboxIndex = index;
    lightboxImg.src = galleryImages[index].src;
    lightboxImg.alt = galleryImages[index].alt;
    lightbox.classList.add('active');
    document.body.style.overflow = 'hidden';
  }
  function closeLightbox() {
    if (!lightbox) return;
    lightbox.classList.remove('active');
    document.body.style.overflow = '';
  }
  function showLightboxImage(index) {
    if (index < 0) index = galleryImages.length - 1;
    if (index >= galleryImages.length) index = 0;
    currentLightboxIndex = index;
    lightboxImg.src = galleryImages[index].src;
    lightboxImg.alt = galleryImages[index].alt;
  }

  galleryItems.forEach((item, i) => item.addEventListener('click', () => openLightbox(i)));
  if (lightboxClose) lightboxClose.addEventListener('click', closeLightbox);
  if (lightboxPrev) lightboxPrev.addEventListener('click', () => showLightboxImage(currentLightboxIndex - 1));
  if (lightboxNext) lightboxNext.addEventListener('click', () => showLightboxImage(currentLightboxIndex + 1));
  if (lightbox) {
    lightbox.addEventListener('click', (e) => { if (e.target === lightbox) closeLightbox(); });
  }
  document.addEventListener('keydown', (e) => {
    if (!lightbox || !lightbox.classList.contains('active')) return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') showLightboxImage(currentLightboxIndex - 1);
    if (e.key === 'ArrowRight') showLightboxImage(currentLightboxIndex + 1);
  });

  if (contactForm) {
    function validateEmail(email) {
      return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    }
    function showError(input, message) {
      input.classList.add('error');
      const msg = input.parentElement.querySelector('.error-msg');
      if (msg) msg.textContent = message;
    }
    function clearError(input) {
      input.classList.remove('error');
      const msg = input.parentElement.querySelector('.error-msg');
      if (msg) msg.textContent = '';
    }
    contactForm.addEventListener('submit', (e) => {
      e.preventDefault();
      if (formStatus) { formStatus.textContent = ''; formStatus.className = 'form-status'; }
      const name = document.getElementById('name');
      const email = document.getElementById('email');
      const subject = document.getElementById('subject');
      const message = document.getElementById('message');
      let valid = true;
      [name, email, subject, message].forEach(clearError);
      if (!name.value.trim()) { showError(name, 'Name is required'); valid = false; }
      if (!email.value.trim()) { showError(email, 'Email is required'); valid = false; }
      else if (!validateEmail(email.value.trim())) { showError(email, 'Please enter a valid email'); valid = false; }
      if (!subject.value.trim()) { showError(subject, 'Subject is required'); valid = false; }
      if (!message.value.trim()) { showError(message, 'Message is required'); valid = false; }
      if (!valid) {
        if (formStatus) { formStatus.textContent = 'Please fix the errors above.'; formStatus.classList.add('error'); }
        return;
      }
      const submitBtn = document.getElementById('submitBtn');
      if (submitBtn) { submitBtn.disabled = true; submitBtn.textContent = 'Sending...'; }
      setTimeout(() => {
        if (formStatus) {
          formStatus.textContent = 'Thank you! Your message has been received. I will get back to you soon.';
          formStatus.classList.add('success');
        }
        contactForm.reset();
        if (submitBtn) { submitBtn.disabled = false; submitBtn.textContent = 'Send Message'; }
      }, 900);
    });
    contactForm.querySelectorAll('input, textarea').forEach((el) => {
      el.addEventListener('input', () => clearError(el));
    });
  }

  if (downloadCv) {
    downloadCv.addEventListener('click', (e) => {
      e.preventDefault();
      alert('CV download will be available soon. Please contact me via email or WhatsApp for my resume.');
    });
  }
})();
