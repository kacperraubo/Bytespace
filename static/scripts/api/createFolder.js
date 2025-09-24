import { generateRequestHeaders } from './generateRequestHeaders.js';
import { wrapResponse } from './wrapResponse.js';
import { json } from './utils.js';

const createFolder = async ({ parentFolderId, name }) => {
    const url = `/folder/create`;

    return wrapResponse(
        fetch(url, {
            method: 'POST',
            headers: generateRequestHeaders(),
            body: json({ parent_folder_id: parentFolderId, name }),
        }),
    );
};

export { createFolder };
