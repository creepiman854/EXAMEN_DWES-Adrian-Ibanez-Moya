CREATE DATABASE IF NOT EXISTS examen;

USE examen;

CREATE TABLE IF NOT EXISTS usuarios(
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(200) NOT NULL UNIQUE,
    password TEXT NOT NULL,
    rol VARCHAR(20) NOT NULL
);

CREATE TABLE IF NOT EXISTS favoritos(
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    char_id INT UNSIGNED NOT NULL,
    user_id INT UNSIGNED,
    char_image TEXT,
    char_name VARCHAR(200) NOT NULL,
    char_species VARCHAR(200) NOT NULL,
    char_status VARCHAR(200) NOT NULL,
    CONSTRAINT fav_user_id FOREIGN KEY (user_id) REFERENCES usuarios(id) ON DELETE CASCADE ON UPDATE CASCADE
);

INSERT INTO usuarios VALUES (NULL, "admin", "admin@admin.com", "adminadmin", "ADMIN")

