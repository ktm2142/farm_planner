# Farm Planner

A Django web application for planning and tracking a farm's harvest season.
You can manage fields, crops, storages, drivers, vehicles and trailers,
schedule harvests, assign machinery and drivers to them, and keep an archive
of finished harvests.

Portfolio project for Mate Academy.

---

## Table of contents

- [Note for the Mate Academy mentor](#note-for-the-mate-academy-mentor)
- [Features](#features)
- [Database structure](#database-structure)
- [Business rules and validation](#business-rules-and-validation)
- [Installation](#installation)
- [Project structure](#project-structure)
- [Use of AI](#use-of-ai)

---

## Note for the Mate Academy mentor

While designing the `Harvest` model I ran into a problem: once a harvest got
the `completed` status, it could still be edited freely (field, crop, storage,
vehicles, drivers). For a finished harvest this makes no sense, because the
result should be a fixed record of what actually happened.

To solve this I created a separate model, **`HarvestArchive`**:

- A finished harvest is not just switched to `completed`. Instead, the user
  archives it via the "add to archive" page and enters the amount of tons
  harvested.
- The archive stores a **snapshot**: field, crop and storage names as plain
  text, and the list of vehicles, drivers and trailers as JSON. It has no
  foreign keys, so it stays correct even if the original field, vehicle or
  driver is deleted or changed later.
- The original `Harvest` is deleted in the same database transaction
  (`transaction.atomic()`), so a harvest can never be lost if saving the
  archive fails.
- Because of this, the `completed` status cannot be set through
  `HarvestForm`. A harvest is finished only by archiving it.
- In the archive only `tons_harvested` can be edited (to fix a typo in the
  weight). Everything else is read-only.

This is the main difference from the learning project, which had no such
logic. See [Use of AI](#use-of-ai) for how this part was built.

---

## Features

- **Dashboard** with totals (fields, crops, storages, drivers, vehicles,
  trailers, total area), number of active harvests, the 5 nearest scheduled
  harvests and a session-based visit counter.
- **Full CRUD** for: fields, crops, storages, drivers, trailers, vehicles,
  harvests.
- **Harvest planning:** each harvest has a field, crop, storage, start date and
  status (`scheduled` / `in progress`).
- **Machinery assignment:** add vehicles to a harvest, each with a driver and
  (when needed) a trailer. The "Save and add another" button lets you add
  several vehicles in a row.
- **Harvest archive:** snapshots of finished harvests with the harvested
  amount (list, detail, edit tons, delete).
- **Search** on every list page and **pagination** (5 items per page).
- **Authentication required:** all pages except the dashboard need a login
  (`LoginRequiredMixin`).

---

## Database structure

![Database structure](docs/harvest_db_structure.png)

| Model | Purpose |
|---|---|
| `Field` | Farm field: name and area in hectares |
| `Crop` | Crop name |
| `Storage` | Storage: name and capacity in tons |
| `Driver` | Driver: name, phone, hire date, experience |
| `Trailer` | Trailer: type, capacity (1-24 t), unique license plate |
| `Vehicle` | Combine harvester, tractor or truck: model, optional load capacity (1-40 t), unique license plate |
| `Harvest` | Planned or running harvest; links field, crop, storage |
| `HarvestVehicle` | "Through" model of `Harvest` <-> `Vehicle`: adds driver and optional trailer |
| `HarvestArchive` | Standalone snapshot of a finished harvest (no foreign keys) |

---

## Business rules and validation

**Vehicle**
- A combine harvester cannot have a load capacity (only tractors and trucks).

**Harvest**
- A harvest cannot be created with a start date in the past (editing existing
  harvests is still allowed).
- Status `completed` cannot be set manually: use the archive instead.

**Vehicle in a harvest (`HarvestVehicle`)**
- The same vehicle, driver or trailer cannot be used twice in one harvest.
- A combine harvester cannot have a trailer.
- A tractor or truck must have a trailer.

**Deletion**
- A vehicle that is assigned to a harvest cannot be deleted. The user sees an
  error message and must remove it from the harvest first.
- Foreign keys from `Harvest` and `HarvestVehicle` use `PROTECT`, so used
  fields, crops, storages and drivers are protected from accidental deletion.

---

## Installation

> Fill in the exact project folder name, Python version and repository URL.

1. Clone the repository and go to the project folder:

   ```bash
   git clone <repository-url>
   cd <project-folder>
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Apply migrations:

   ```bash
   python manage.py migrate
   ```

5. Create a user (all pages except the dashboard require login):

   ```bash
   python manage.py createsuperuser
   ```

6. Run the server:

   ```bash
   python manage.py runserver
   ```

   Open http://127.0.0.1:8000/ and log in.

---

## Project structure

```
harvest_app/
├── models.py     # Field, Crop, Storage, Driver, Trailer, Vehicle,
│                 # Harvest, HarvestVehicle, HarvestArchive
├── forms.py      # ModelForms, SearchForm and validation rules
├── views.py      # Class-based views (list/create/update/delete) + dashboard
├── urls.py       # Routes, app_name = "harvest_app"
└── templates/harvest_app/
```

---

## Use of AI

I used AI while working on this project. I want to be open about it:
I would not have been able to write the `HarvestArchive` logic on my own,
including everything around it in the forms and views, such as building the
snapshot of the harvest (with vehicles stored as JSON), deleting the original
harvest inside a transaction, and the validation in `HarvestVehicleForm`.

I came up with the idea of the project, the models and the problem that
`HarvestArchive` solves. AI helped me turn it into working code. I went
through that code afterwards to understand how it works.
