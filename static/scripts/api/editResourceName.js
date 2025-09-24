import { generateRequestHeaders } from './generateRequestHeaders.js';
import { wrapResponse } from './wrapResponse.js';
import { json } from './utils.js';

const editResourceName = async ({ type, id, name }) => {
    const url = `/${type}/${id}/edit/name`;

    return wrapResponse(
        fetch(url, {
            method: 'POST',
            headers: generateRequestHeaders(),
            body: json({ name }),
        }),
    );
};

export { editResourceName };
