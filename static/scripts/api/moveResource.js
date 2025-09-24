import { generateRequestHeaders } from './generateRequestHeaders.js';
import { wrapResponse } from './wrapResponse.js';
import { json } from './utils.js';

const moveResource = async ({ type, id, index }) => {
    const url = `/${type}/${id}/move`;

    return wrapResponse(
        fetch(url, {
            method: 'POST',
            headers: generateRequestHeaders(),
            body: json({ index }),
        }),
    );
};

export { moveResource };
