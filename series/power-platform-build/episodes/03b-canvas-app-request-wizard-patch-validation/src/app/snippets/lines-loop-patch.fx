ForAll(cart As line,
    Patch('Purchase request lines', Defaults('Purchase request lines'), {
        Item: line.Item,
        'Purchase request': header,
        'Catalog item': LookUp('Catalog items', 'Catalog item' = line.ItemId),
        Quantity: line.Quantity,
        'Unit price': line.UnitPrice
    }))
