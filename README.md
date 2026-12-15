# Argon Bhujel — Immersive 3D Portfolio

The homepage is a standalone, interactive Three.js world served by the existing Flask application.

## Experience
- Procedurally built hybrid campus with a welcome plaza, developer studio, project gallery, technology lab and contact building.
- Third-person avatar with WASD / arrow-key movement.
- Mouse drag camera rotation.
- Mobile touch joystick and tap-to-interact.
- Contextual panels populated from the existing portfolio settings, projects and services.
- Reduced-motion styling and a no-JavaScript fallback note.

## Stack
- Flask + Jinja2 (existing backend and admin)
- Three.js ES modules from jsDelivr CDN
- Vanilla CSS and JavaScript
- Existing SQLite / Neon PostgreSQL data layer

## Local run
1. Install Python dependencies: `pip install -r requirements.txt`
2. Configure `.env` using `.env.example` if needed.
3. Run `python run.py`
4. Open the local URL printed by Flask.

The homepage converts database rows to dictionaries before serializing them into the Three.js scene, supporting both SQLite and PostgreSQL.

## Notes
The 3D environment is generated from Three.js geometry so the first version does not depend on large model downloads. Replace or augment scene pieces with optimized GLB assets as custom Blender models are prepared. The existing admin panel and database remain available; the public homepage no longer uses the previous scrolling portfolio layout.
