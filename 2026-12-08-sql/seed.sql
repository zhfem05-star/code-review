-- seed.sql : Pagila 원본 테이블 일부(customer, payment) + 보조 함수 last_day + 테스트 데이터 (PostgreSQL 16)
-- 실행: psql -U postgres -d pagila -f seed.sql   (다시 실행하면 전부 초기화됨)
-- 테이블·함수 정의는 xzilla/pagila의 pagila-schema.sql에서 필요한 컬럼만 가져왔다.

DROP PROCEDURE IF EXISTS public.rewards_report(integer, numeric, date, refcursor, refcursor);
DROP TABLE IF EXISTS public.payment CASCADE;
DROP TABLE IF EXISTS public.customer CASCADE;
DROP FUNCTION IF EXISTS public.last_day(timestamp without time zone);

CREATE FUNCTION public.last_day(timestamp without time zone) RETURNS date
    LANGUAGE sql IMMUTABLE STRICT
    AS $_$
  SELECT CASE
    WHEN EXTRACT(MONTH FROM $1) = 12 THEN
      (((EXTRACT(YEAR FROM $1) + 1) operator(pg_catalog.||) '-01-01')::date - INTERVAL '1 day')::date
    ELSE
      ((EXTRACT(YEAR FROM $1) operator(pg_catalog.||) '-' operator(pg_catalog.||) (EXTRACT(MONTH FROM $1) + 1) operator(pg_catalog.||) '-01')::date - INTERVAL '1 day')::date
    END
$_$;

CREATE TABLE public.customer (
    customer_id integer PRIMARY KEY,
    store_id smallint NOT NULL,
    first_name character varying(45) NOT NULL,
    last_name character varying(45) NOT NULL,
    email character varying(50),
    activebool boolean DEFAULT true NOT NULL,
    create_date date DEFAULT CURRENT_DATE NOT NULL
);

CREATE TABLE public.payment (
    payment_id integer NOT NULL,
    customer_id smallint NOT NULL,
    staff_id smallint NOT NULL,
    rental_id integer NOT NULL,
    amount numeric(5,2) NOT NULL,
    payment_date timestamp without time zone NOT NULL
)
PARTITION BY RANGE (payment_date);

CREATE TABLE public.payment_p0000_default PARTITION OF public.payment DEFAULT;
CREATE TABLE public.payment_p2007_01 PARTITION OF public.payment FOR VALUES FROM ('2007-01-01 00:00:00') TO ('2007-02-01 00:00:00');
CREATE TABLE public.payment_p2007_02 PARTITION OF public.payment FOR VALUES FROM ('2007-02-01 00:00:00') TO ('2007-03-01 00:00:00');
CREATE TABLE public.payment_p2007_03 PARTITION OF public.payment FOR VALUES FROM ('2007-03-01 00:00:00') TO ('2007-04-01 00:00:00');

CREATE INDEX idx_fk_payment_p2007_01_customer_id ON public.payment_p2007_01 USING btree (customer_id);
CREATE INDEX idx_fk_payment_p2007_02_customer_id ON public.payment_p2007_02 USING btree (customer_id);
CREATE INDEX idx_fk_payment_p2007_03_customer_id ON public.payment_p2007_03 USING btree (customer_id);

INSERT INTO public.customer (customer_id, store_id, first_name, last_name, email, create_date) VALUES
    (1, 1, 'MARY',     'SMITH',    'mary.smith@example.org',     '2006-02-14'),
    (2, 1, 'PATRICIA', 'JOHNSON',  'patricia.johnson@example.org','2006-02-14'),
    (3, 1, 'LINDA',    'WILLIAMS', 'linda.williams@example.org', '2006-02-14'),
    (4, 2, 'BARBARA',  'JONES',    'barbara.jones@example.org',  '2006-02-14'),
    (5, 1, 'ELIZABETH','BROWN',    'elizabeth.brown@example.org','2006-02-14'),
    (6, 2, 'JENNIFER', 'DAVIS',    'jennifer.davis@example.org', '2006-02-14'),
    (7, 1, 'MARIA',    'MILLER',   'maria.miller@example.org',   '2006-02-14'),
    (8, 2, 'SUSAN',    'WILSON',   'susan.wilson@example.org',   '2006-02-14');

INSERT INTO public.payment (payment_id, customer_id, staff_id, rental_id, amount, payment_date) VALUES
    (1001, 1, 1, 2001,  5.99, '2007-02-03 10:12:00'),
    (1002, 1, 2, 2002,  7.99, '2007-02-09 18:40:00'),
    (1003, 1, 1, 2003,  4.99, '2007-02-16 09:05:00'),
    (1004, 1, 2, 2004,  6.99, '2007-02-25 21:30:00'),
    (1005, 2, 1, 2005,  9.99, '2007-02-02 13:00:00'),
    (1006, 2, 1, 2006, 10.99, '2007-02-11 15:20:00'),
    (1007, 2, 2, 2007,  8.99, '2007-02-20 11:45:00'),
    (1008, 3, 2, 2008,  4.99, '2007-02-04 12:00:00'),
    (1009, 3, 1, 2009,  4.99, '2007-02-12 16:10:00'),
    (1010, 3, 2, 2010,  5.03, '2007-02-19 19:55:00'),
    (1011, 3, 1, 2011,  4.99, '2007-02-26 08:30:00'),
    (1012, 4, 1, 2012,  5.99, '2007-02-06 14:00:00'),
    (1013, 4, 2, 2013,  6.99, '2007-02-14 17:25:00'),
    (1014, 4, 1, 2014,  4.99, '2007-02-22 10:50:00'),
    (1015, 4, 2, 2015,  5.99, '2007-02-28 23:30:00'),
    (1016, 5, 1, 2016,  7.99, '2007-01-31 22:00:00'),
    (1017, 5, 2, 2017,  6.99, '2007-02-07 20:15:00'),
    (1018, 5, 1, 2018,  8.99, '2007-02-15 13:40:00'),
    (1019, 5, 2, 2019,  9.99, '2007-02-23 18:05:00'),
    (1020, 5, 1, 2020,  5.99, '2007-03-01 00:10:00'),
    (1021, 6, 1, 2021,  8.99, '2007-01-05 11:00:00'),
    (1022, 6, 2, 2022,  7.99, '2007-01-11 19:30:00'),
    (1023, 6, 1, 2023,  9.99, '2007-01-17 14:45:00'),
    (1024, 6, 2, 2024,  6.99, '2007-01-23 16:20:00'),
    (1025, 6, 1, 2025,  5.99, '2007-01-29 10:10:00'),
    (1026, 8, 2, 2026,  4.99, '2007-03-04 12:30:00'),
    (1027, 8, 1, 2027,  6.99, '2007-03-10 09:15:00'),
    (1028, 8, 2, 2028,  5.99, '2007-03-18 20:40:00'),
    (1029, 8, 1, 2029,  4.99, '2007-03-27 15:55:00'),
    (1030, 7, 1, 2030,  2.99, '2006-12-30 17:00:00');
