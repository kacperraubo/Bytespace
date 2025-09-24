import { generateRequestHeaders } from './generateRequestHeaders.js';
import { wrapResponse } from './wrapResponse.js';
import { json } from './utils.js';

const createUrl = async ({ parentFolderId, url }) => {
    const _url = `/url/create`;

    return wrapResponse(
        fetch(_url, {
            method: 'POST',
            headers: generateRequestHeaders(),
            body: json({ parent_folder_id: parentFolderId, url }),
        }),
    );
};

export { createUrl };
