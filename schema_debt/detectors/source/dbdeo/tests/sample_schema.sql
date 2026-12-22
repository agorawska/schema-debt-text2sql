-- Synthetic MySQL schema used by the tests. Each table triggers a known DbDeo smell.
create table shop.customers
(
    customer_id int unsigned auto_increment
        primary key,
    full_name   varchar(100) not null,
    code        int          not null,
    phone1      varchar(20)  null,
    phone2      varchar(20)  null,
    notes       text charset utf8 null,
    profile     json         null,
    created_at  timestamp default current_timestamp on update current_timestamp not null,
    constraint customers_full_name_uindex
        unique (full_name)
)
    charset = utf8;

create table shop.categories
(
    category_id int auto_increment
        primary key,
    parent_id   int null,
    name        varchar(50) not null,
    constraint fk_categories_parent
        foreign key (parent_id) references shop.categories (category_id)
            on update cascade on delete set null
);

create table shop.products
(
    product_id  int auto_increment
        primary key,
    category_id int          not null,
    code        varchar(20)  not null,
    name        varchar(100) not null,
    price       float        not null,
    stock       int          not null,
    weight      int          null,
    colour      varchar(20)  null,
    size_label  varchar(20)  null,
    description text         null,
    active      tinyint(1)   not null,
    constraint fk_products_categories
        foreign key (category_id) references shop.categories (category_id)
);

create table shop.settings
(
    setting_id    int auto_increment
        primary key,
    setting_name  varchar(50)  not null,
    setting_value varchar(255) null
);

create table shop.session
(
    id   int auto_increment
        primary key,
    data text null
);

create table shop.audit1
(
    id      int auto_increment
        primary key,
    message varchar(100) null
);

create table shop.audit2
(
    id      int auto_increment
        primary key,
    message varchar(100) null
);

create index fk_products_categories_idx
    on shop.products (category_id);

alter table shop.settings
    add constraint fk_settings_customers
        foreign key (setting_id) references shop.customers (customer_id);
