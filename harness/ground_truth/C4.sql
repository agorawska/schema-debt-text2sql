SELECT fc.category_name, COUNT(f.faq_id) AS n FROM faq f INNER JOIN faq_category fc ON f.faq_category_id = fc.category_id GROUP BY fc.category_id, fc.category_name ORDER BY n DESC LIMIT 1;
