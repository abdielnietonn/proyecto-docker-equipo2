CREATE TABLE IF NOT EXISTS productos (
  sku       VARCHAR(30)  PRIMARY KEY,
  nombre    VARCHAR(100) NOT NULL,
  categoria VARCHAR(60)  NOT NULL,
  cantidad  INT          NOT NULL DEFAULT 0
);

