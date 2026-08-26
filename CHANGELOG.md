# Changelog

All notable changes to this project are documented here. This project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- **Accounts & profiles** — registration, login, sessions and editable profiles,
  with server-rendered auth and profile screens.
- **Recipes** — data model, CRUD API with ownership, ingredient scaling and
  metric/imperial unit conversion, a step-by-step cook-mode API, and browse,
  detail, create/edit and guided-cooking UIs.
- **Media & photos** — a filesystem media store, image upload with validation,
  thumbnail generation and serving, camera capture, a gallery, and attaching
  photos to recipes and cooks.
- **Cooking journal** — logging cooks against recipes with notes, outcome,
  self-rating and photos, plus history and detail UIs.
- **Community reviews** — star ratings and comments on cooks, rating
  aggregation, abuse reporting and a moderation queue, with public cook pages.
- **Search, feed & discovery** — recipe and user search, follow relationships,
  a ranked activity feed and discovery, with search, feed and profile UIs.
- **Quality & delivery** — a broad test suite (unit, integration and end-to-end),
  container packaging, a production config guard, and a CI pipeline with lint,
  coverage and image build.
