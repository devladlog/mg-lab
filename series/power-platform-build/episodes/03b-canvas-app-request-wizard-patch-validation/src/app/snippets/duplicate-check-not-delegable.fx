Filter('Purchase request lines',
    'Catalog item'.'Catalog item' = itemId && 'Created By'.User = CurrentUser.User &&
    DateDiff('Created On', Now(), TimeUnit.Days) <= 14)
