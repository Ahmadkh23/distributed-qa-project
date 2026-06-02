# Distributed Order System Simulation

A lightweight, asynchronous FastAPI application that simulates a distributed e-commerce order system. It demonstrates how to handle incoming orders, prevent duplicate transactions using **Idempotency Keys**, and offload heavy tasks (like sending notifications) to **Asynchronous Background Workers**.

---

##  Features

* **FastAPI Engine:** High-performance, asynchronous REST API endpoints.
* **Idempotency Protection:** Prevents double-charging/duplicate orders if a user clicks "Submit" multiple times.
* **Non-Blocking Background Worker:** Simulates a separate task worker that processes orders and handles random failures (30% failure rate simulation) without slowing down the user experience.
* **Data Validation:** Handled strictly via Pydantic models.

---

##  Setup and Installation

### 1. Clone or open the directory
Make sure you are inside your project folder:
```bash
cd distributed-qa-project