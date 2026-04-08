CREATE DATABASE IF NOT EXISTS parcel_tracking
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE parcel_tracking;

CREATE TABLE IF NOT EXISTS users (
    id          INT             NOT NULL AUTO_INCREMENT,
    username    VARCHAR(100)    NOT NULL UNIQUE,
    email       VARCHAR(150)    NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    full_name   VARCHAR(150)    NULL,
    phone       VARCHAR(20)     NULL,
    created_at  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME        NULL ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_users_email (email),
    INDEX idx_users_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS parcels (
    id                  INT             NOT NULL AUTO_INCREMENT,
    user_id             INT             NOT NULL,
    tracking_no         VARCHAR(100)    NOT NULL,
    carrier             VARCHAR(100)    NOT NULL,
    status              ENUM('Pending', 'Shipped', 'In Transit', 'Delivered')
                                        NOT NULL DEFAULT 'Pending',
    description         TEXT            NULL,
    sender_name         VARCHAR(150)    NULL,
    receiver_name       VARCHAR(150)    NULL,
    origin              VARCHAR(200)    NULL,
    destination         VARCHAR(200)    NULL,
    estimated_delivery  DATETIME        NULL,
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME        NULL ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_parcels_user_id (user_id),
    INDEX idx_parcels_tracking_no (tracking_no),
    UNIQUE KEY uq_user_tracking_no (user_id, tracking_no),
    CONSTRAINT fk_parcels_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS tracking_events (
    id          INT             NOT NULL AUTO_INCREMENT,
    parcel_id   INT             NOT NULL,
    status      ENUM('Pending', 'Shipped', 'In Transit', 'Delivered')
                                NOT NULL,
    location    VARCHAR(200)    NULL,
    notes       TEXT            NULL,
    timestamp   DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_tracking_events_parcel_id (parcel_id),
    CONSTRAINT fk_tracking_events_parcel
        FOREIGN KEY (parcel_id) REFERENCES parcels(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS purchase_history (
    id                  INT             NOT NULL AUTO_INCREMENT,
    user_id             INT             NOT NULL,
    parcel_id           INT             NULL,
    item_name           VARCHAR(255)    NOT NULL,
    item_description    TEXT            NULL,
    amount              DECIMAL(10, 2)  NOT NULL,
    quantity            INT             NOT NULL DEFAULT 1,
    shop_name           VARCHAR(150)    NULL,
    purchase_date       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_purchase_user_id (user_id),
    INDEX idx_purchase_parcel_id (parcel_id),
    CONSTRAINT fk_purchase_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_purchase_parcel
        FOREIGN KEY (parcel_id) REFERENCES parcels(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SHOW TABLES;
SELECT 'Database setup completed successfully!' AS message;
