SELECT v.voivodeship_name, COUNT(c.city_id) FROM city c INNER JOIN voivodeships v ON c.voivodeship_id = v.voivodeship_id GROUP BY v.voivodeship_name;
