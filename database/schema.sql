-- AgriSmart AI - MySQL Database Schema
-- Compatible with MySQL 8.0+

CREATE DATABASE IF NOT EXISTS agrismart_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE agrismart_ai;

-- 1. Users table (Farmers & Administrators)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('farmer', 'admin') NOT NULL DEFAULT 'farmer',
    phone VARCHAR(30) NULL,
    location VARCHAR(150) NULL,
    farm_size_hectares DECIMAL(10, 2) DEFAULT 2.50,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 2. Crop Catalog (Managed by Admin)
CREATE TABLE IF NOT EXISTS crop_catalog (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE,
    season VARCHAR(60) NOT NULL,
    ideal_n_min FLOAT NOT NULL,
    ideal_n_max FLOAT NOT NULL,
    ideal_p_min FLOAT NOT NULL,
    ideal_p_max FLOAT NOT NULL,
    ideal_k_min FLOAT NOT NULL,
    ideal_k_max FLOAT NOT NULL,
    ideal_ph_min FLOAT NOT NULL,
    ideal_ph_max FLOAT NOT NULL,
    water_requirement_mm FLOAT NOT NULL,
    description TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 3. Crop Recommendation History
CREATE TABLE IF NOT EXISTS crop_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    nitrogen FLOAT NOT NULL,
    phosphorus FLOAT NOT NULL,
    potassium FLOAT NOT NULL,
    temperature FLOAT NOT NULL,
    humidity FLOAT NOT NULL,
    ph FLOAT NOT NULL,
    rainfall FLOAT NOT NULL,
    recommended_crop VARCHAR(80) NOT NULL,
    confidence FLOAT NOT NULL,
    top_alternatives JSON NULL,
    explanation TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 4. Crop Yield Prediction History
CREATE TABLE IF NOT EXISTS yield_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop VARCHAR(80) NOT NULL,
    region VARCHAR(100) NOT NULL,
    season VARCHAR(60) NOT NULL,
    area_hectares FLOAT NOT NULL,
    rainfall_mm FLOAT NOT NULL,
    temperature_c FLOAT NOT NULL,
    fertilizer_kg_per_ha FLOAT NOT NULL,
    pesticide_kg_per_ha FLOAT NOT NULL,
    predicted_yield_ton_per_ha FLOAT NOT NULL,
    total_expected_production_tons FLOAT NOT NULL,
    explanation TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 5. Plant Disease Detection Reports
CREATE TABLE IF NOT EXISTS disease_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    image_filename VARCHAR(255) NOT NULL,
    crop_type VARCHAR(80) NULL,
    detected_disease VARCHAR(120) NOT NULL,
    confidence FLOAT NOT NULL,
    severity VARCHAR(40) NOT NULL,
    treatment_advice TEXT NOT NULL,
    prevention_tips TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 6. Fertilizer Recommendations
CREATE TABLE IF NOT EXISTS fertilizer_recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop VARCHAR(80) NOT NULL,
    soil_type VARCHAR(60) NOT NULL,
    nitrogen FLOAT NOT NULL,
    phosphorus FLOAT NOT NULL,
    potassium FLOAT NOT NULL,
    ph FLOAT NOT NULL,
    moisture FLOAT NOT NULL,
    recommended_fertilizer VARCHAR(100) NOT NULL,
    dosage_kg_per_ha FLOAT NOT NULL,
    nutrient_status JSON NULL,
    application_guide TEXT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 7. Smart Irrigation Schedules
CREATE TABLE IF NOT EXISTS irrigation_schedules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop VARCHAR(80) NOT NULL,
    soil_type VARCHAR(60) NOT NULL,
    soil_moisture FLOAT NOT NULL,
    temperature FLOAT NOT NULL,
    humidity FLOAT NOT NULL,
    rainfall_forecast_mm FLOAT NOT NULL,
    growth_stage VARCHAR(60) NOT NULL,
    irrigation_needed BOOLEAN NOT NULL,
    recommended_water_mm FLOAT NOT NULL,
    frequency_days INT NOT NULL,
    best_time_of_day VARCHAR(60) NOT NULL,
    schedule_notes TEXT NOT NULL,
    status ENUM('scheduled', 'completed', 'skipped') NOT NULL DEFAULT 'scheduled',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 8. AI Assistant Chat History
CREATE TABLE IF NOT EXISTS chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    role ENUM('user', 'assistant') NOT NULL,
    message TEXT NOT NULL,
    provider VARCHAR(50) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 9. System Activity Logs (Admin Audit Trail)
CREATE TABLE IF NOT EXISTS activity_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    action VARCHAR(100) NOT NULL,
    module VARCHAR(60) NOT NULL,
    details TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);
