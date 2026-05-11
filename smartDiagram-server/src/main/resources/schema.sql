CREATE DATABASE IF NOT EXISTS `smart_diagram`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `smart_diagram`;

CREATE TABLE IF NOT EXISTS `user` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `openid` VARCHAR(64) NOT NULL,
  `unionid` VARCHAR(64) DEFAULT NULL,
  `nickname` VARCHAR(64) DEFAULT NULL,
  `avatar_url` VARCHAR(512) DEFAULT NULL,
  `status` TINYINT NOT NULL DEFAULT 1,
  `last_login_at` DATETIME DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_openid` (`openid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `chart_template` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(128) NOT NULL,
  `chart_type` VARCHAR(32) NOT NULL,
  `description` VARCHAR(512) DEFAULT NULL,
  `source_data` JSON NOT NULL,
  `thumbnail_url` VARCHAR(512) DEFAULT NULL,
  `use_count` INT NOT NULL DEFAULT 0,
  `status` TINYINT NOT NULL DEFAULT 1,
  `created_by` BIGINT DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_chart_type` (`chart_type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `user_chart` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NOT NULL,
  `title` VARCHAR(256) NOT NULL,
  `chart_type` VARCHAR(32) NOT NULL,
  `source_input` TEXT DEFAULT NULL,
  `ir_data` JSON NOT NULL,
  `svg_url` VARCHAR(2048) DEFAULT NULL,
  `png_url` VARCHAR(2048) DEFAULT NULL,
  `vsdx_url` VARCHAR(2048) DEFAULT NULL,
  `thumbnail_url` VARCHAR(2048) DEFAULT NULL,
  `source_template_id` BIGINT DEFAULT NULL,
  `status` TINYINT NOT NULL DEFAULT 1,
  `deleted_at` DATETIME DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_chart_type` (`chart_type`),
  KEY `idx_status` (`status`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `admin_user` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(64) NOT NULL,
  `password_hash` VARCHAR(256) NOT NULL,
  `role` VARCHAR(32) NOT NULL DEFAULT 'admin',
  `nickname` VARCHAR(64) DEFAULT NULL,
  `status` TINYINT NOT NULL DEFAULT 1,
  `last_login_at` DATETIME DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `system_config` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `config_key` VARCHAR(128) NOT NULL,
  `config_value` TEXT NOT NULL,
  `description` VARCHAR(256) DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_config_key` (`config_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `chart_generation_log` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT DEFAULT NULL,
  `chart_type` VARCHAR(32) NOT NULL,
  `input_summary` VARCHAR(256) DEFAULT NULL,
  `duration_ms` INT NOT NULL,
  `status` VARCHAR(16) NOT NULL,
  `error_msg` VARCHAR(1024) DEFAULT NULL,
  `ip_address` VARCHAR(64) DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO `admin_user` (`username`, `password_hash`, `role`, `nickname`) VALUES
('admin', '$2b$10$6sJLcC2xhEeOBjXqaPCkA.hn95SepRTJ6a00Z3BZKwVHaiumNFUje', 'super_admin', 'Super Admin')
ON DUPLICATE KEY UPDATE `id` = `id`;

-- Seed templates for demo
INSERT INTO `chart_template` (`name`, `chart_type`, `description`, `source_data`, `use_count`, `status`) VALUES
('User Order ER', 'er', 'User-order-product ER diagram from CREATE TABLE statements', '{\"type\":\"er\",\"input\":\"CREATE TABLE `user` (\\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\\n  `name` VARCHAR(64) NOT NULL,\\n  `email` VARCHAR(128) DEFAULT NULL,\\n  PRIMARY KEY (`id`)\\n);\\n\\nCREATE TABLE `order` (\\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\\n  `user_id` BIGINT NOT NULL,\\n  `amount` DECIMAL(10,2) NOT NULL,\\n  `status` TINYINT DEFAULT 0,\\n  PRIMARY KEY (`id`)\\n);\\n\\nCREATE TABLE `product` (\\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\\n  `name` VARCHAR(128) NOT NULL,\\n  `price` DECIMAL(10,2) NOT NULL,\\n  PRIMARY KEY (`id`)\\n);\\n\\nCREATE TABLE `order_item` (\\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\\n  `order_id` BIGINT NOT NULL,\\n  `product_id` BIGINT NOT NULL,\\n  `qty` INT NOT NULL DEFAULT 1,\\n  PRIMARY KEY (`id`)\\n);\"}', 0, 1),
('Login Flow', 'flow', 'User login flow chart with validation and retry', '{\"type\":\"flow\",\"input\":\"start -> input credentials -> validate -> {decision} -> [yes] welcome page -> end / [no] show error -> retry -> input credentials\"}', 0, 1),
('Shopping Cart Flow', 'flow', 'Shopping cart checkout process flow', '{\"type\":\"flow\",\"input\":\"start -> browse products -> add to cart -> {checkout?} -> [continue] view cart -> {login?} -> [yes] shipping info / [no] login -> shipping info -> payment -> order confirm -> end / [cancel] continue browsing -> browse products\"}', 0, 1),
('User Class Diagram', 'class', 'Sample Java class diagram with User/Order/Product classes', '{\"type\":\"class\",\"input\":\"public class User {\\n    private Long id;\\n    private String name;\\n    private String email;\\n    public String getName() { return name; }\\n    public void setName(String name) { this.name = name; }\\n}\\n\\npublic class Order {\\n    private Long id;\\n    private Long userId;\\n    private BigDecimal amount;\\n    private Integer status;\\n    public BigDecimal getAmount() { return amount; }\\n}\\n\\npublic interface OrderService {\\n    void createOrder(Order order);\\n    Order findById(Long id);\\n}\\n\\npublic class OrderServiceImpl implements OrderService {\\n    public void createOrder(Order order) {}\\n    public Order findById(Long id) { return null; }\\n}\"}', 0, 1),
('Company ER', 'er', 'Company department-employee-project ER diagram', '{\"type\":\"er\",\"input\":\"CREATE TABLE `department` (\\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\\n  `name` VARCHAR(128) NOT NULL,\\n  `manager_id` BIGINT DEFAULT NULL,\\n  PRIMARY KEY (`id`)\\n);\\n\\nCREATE TABLE `employee` (\\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\\n  `name` VARCHAR(64) NOT NULL,\\n  `dept_id` BIGINT NOT NULL,\\n  `title` VARCHAR(64) DEFAULT NULL,\\n  `salary` DECIMAL(10,2) DEFAULT 0,\\n  PRIMARY KEY (`id`)\\n);\\n\\nCREATE TABLE `project` (\\n  `id` BIGINT NOT NULL AUTO_INCREMENT,\\n  `name` VARCHAR(128) NOT NULL,\\n  `dept_id` BIGINT DEFAULT NULL,\\n  `budget` DECIMAL(12,2) DEFAULT 0,\\n  PRIMARY KEY (`id`)\\n);\"}', 0, 1)
ON DUPLICATE KEY UPDATE `id` = `id`;
